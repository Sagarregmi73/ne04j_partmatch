from fastapi import FastAPI, File, UploadFile, HTTPException, Query, Depends
from fastapi.responses import JSONResponse
from typing import Optional
import os
import shutil
from contextlib import asynccontextmanager

from core.config import settings
from application.services.part_service import PartService
from domain.dtos.part_dto import PartDTO, PartResponseDTO, PartUpdateDTO
from domain.dtos.replacement_dto import (
    ReplacementDTO,
    ReplacementsListDTO,
    DeleteReplacementDTO
)
from lib.app.adapter.db_factory import DatabaseFactory


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown"""
    # Startup: Create upload directory
    os.makedirs(settings.upload_dir, exist_ok=True)
    yield
    # Shutdown: Close all database connections
    DatabaseFactory.close_all()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Multi-database part replacement system with Excel upload support",
    lifespan=lifespan
)


def get_db_type(db_type: Optional[str] = Query(None, description="Database type: neo4j, mongodb, postgresql, mysql")) -> str:
    """Dependency to get database type from query parameter or config"""
    return db_type if db_type else settings.db_type


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "default_db": settings.db_type,
        "id_generation": "enabled",  # Marker to verify server restarted with new code
        "endpoints": {
            "upload": "/upload_excel",
            "replacements": "/replacements/{partnumber}",
            "part": "/part/",
            "replacement": "/replacement/",
            "health": "/health"
        }
    }


@app.get("/health", tags=["Health"])
async def health_check(db_type: str = Depends(get_db_type)):
    """Check API and database health"""
    try:
        db_health = PartService.health_check(db_type)
        return {
            "api": "healthy",
            "database": db_health
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unavailable: {str(e)}")


@app.post("/upload_excel", tags=["Excel Upload"])
async def upload_excel(
    file: UploadFile = File(..., description="Excel file with part replacement data"),
    db_type: str = Depends(get_db_type)
):
    """
    Upload Excel file with part replacement data.
    
    Expected format:
    - Row 1: Headers
    - Row 2: Labels (material, diameter, thread, grade, hardness, note1-3)
    - Row 3+: Data rows with input_partnumber, output_partnumber, match, and specs
    """
    # Validate file type
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="File must be an Excel file (.xlsx or .xls)")
    
    # Save uploaded file
    file_path = os.path.join(settings.upload_dir, file.filename)
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    # Process file
    try:
        result = PartService.upload_excel(file_path, db_type)
        return {
            "message": "Excel file processed successfully",
            "database": db_type,
            "summary": result
        }
    except ValueError as e:
        # Clean up file on validation error
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Clean up file on processing error
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")


@app.get("/replacements/{partnumber}", response_model=ReplacementsListDTO, tags=["Replacements"])
async def get_replacements(
    partnumber: str,
    db_type: str = Depends(get_db_type)
):
    """
    Get all bidirectional replacement parts for a given part number.
    Returns both perfect and partial matches.
    """
    try:
        replacements = PartService.get_replacements(partnumber, db_type)
        return replacements
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve replacements: {str(e)}")


@app.post("/part/", response_model=PartResponseDTO, tags=["Parts"])
async def create_part(
    part: PartDTO,
    db_type: str = Depends(get_db_type)
):
    """
    Create or update a part node.
    Uses composite key to prevent duplicates.
    """
    try:
        created_part = PartService.create_part(part, db_type)
        return created_part
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create part: {str(e)}")


@app.get("/part/{partnumber}", response_model=PartResponseDTO, tags=["Parts"])
async def get_part(
    partnumber: str,
    db_type: str = Depends(get_db_type)
):
    """Get a part by its part number"""
    try:
        part = PartService.get_part(partnumber, db_type)
        if not part:
            raise HTTPException(status_code=404, detail=f"Part '{partnumber}' not found")
        return part
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve part: {str(e)}")


@app.put("/part/{partnumber}", response_model=PartResponseDTO, tags=["Parts"])
async def update_part(
    partnumber: str,
    updates: PartUpdateDTO,
    db_type: str = Depends(get_db_type)
):
    """Update part specifications"""
    try:
        updated_part = PartService.update_part(partnumber, updates, db_type)
        if not updated_part:
            raise HTTPException(status_code=404, detail=f"Part '{partnumber}' not found")
        return updated_part
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update part: {str(e)}")


@app.delete("/part/{partnumber}", tags=["Parts"])
async def delete_part(
    partnumber: str,
    db_type: str = Depends(get_db_type)
):
    """
    Delete a part and all its replacement relationships.
    This is a destructive operation.
    """
    try:
        deleted = PartService.delete_part(partnumber, db_type)
        if not deleted:
            raise HTTPException(status_code=404, detail=f"Part '{partnumber}' not found")
        return {
            "message": f"Part '{partnumber}' deleted successfully",
            "database": db_type
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete part: {str(e)}")


@app.post("/replacement/", response_model=ReplacementDTO, tags=["Replacements"])
async def create_replacement(
    replacement: ReplacementDTO,
    db_type: str = Depends(get_db_type)
):
    """
    Create or update a replacement edge between two parts.
    Both parts must exist before creating a replacement.
    """
    try:
        created_replacement = PartService.create_replacement(replacement, db_type)
        return created_replacement
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create replacement: {str(e)}")


@app.delete("/replacement/", tags=["Replacements"])
async def delete_replacement(
    replacement: DeleteReplacementDTO,
    db_type: str = Depends(get_db_type)
):
    """
    Delete a specific replacement edge between two parts.
    Does not delete the parts themselves.
    """
    try:
        deleted = PartService.delete_replacement(replacement, db_type)
        if not deleted:
            raise HTTPException(
                status_code=404,
                detail=f"Replacement from '{replacement.input_partnumber}' to '{replacement.output_partnumber}' not found"
            )
        return {
            "message": "Replacement deleted successfully",
            "input_partnumber": replacement.input_partnumber,
            "output_partnumber": replacement.output_partnumber,
            "database": db_type
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete replacement: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
