from typing import Optional
from pydantic import BaseModel, Field, field_validator


class PartDTO(BaseModel):
    """Data Transfer Object for Part"""
    partnumber: str = Field(..., description="Part number")
    material: str = Field(..., description="Material specification")
    diameter: str = Field(..., description="Diameter specification")
    thread: str = Field(..., description="Thread specification")
    grade: str = Field(..., description="Grade specification")
    hardness: str = Field(..., description="Hardness specification")
    note1: Optional[str] = Field(None, description="Additional note 1")
    note2: Optional[str] = Field(None, description="Additional note 2")
    note3: Optional[str] = Field(None, description="Additional note 3")

    @field_validator('partnumber', 'material', 'diameter', 'thread', 'grade', 'hardness')
    @classmethod
    def validate_required_fields(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Required field cannot be empty")
        return v.strip()

    class Config:
        json_schema_extra = {
            "example": {
                "partnumber": "PN12345",
                "material": "Steel",
                "diameter": "10mm",
                "thread": "M10",
                "grade": "8.8",
                "hardness": "HRC35",
                "note1": "Zinc plated",
                "note2": "ISO certified",
                "note3": "High strength"
            }
        }


class PartResponseDTO(BaseModel):
    """Response DTO with ID and part details"""
    id: Optional[str] = Field(None, description="Unique part ID (8-char hash, auto-generated if missing)")
    partnumber: str = Field(..., description="Part number")
    material: str = Field(..., description="Material specification")
    diameter: str = Field(..., description="Diameter specification")
    thread: str = Field(..., description="Thread specification")
    grade: str = Field(..., description="Grade specification")
    hardness: str = Field(..., description="Hardness specification")
    note1: Optional[str] = Field(None, description="Additional note 1")
    note2: Optional[str] = Field(None, description="Additional note 2")
    note3: Optional[str] = Field(None, description="Additional note 3")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "a1b2c3d4",
                "partnumber": "PN12345",
                "material": "Steel",
                "diameter": "10mm",
                "thread": "M10",
                "grade": "8.8",
                "hardness": "HRC35",
                "note1": "Zinc plated",
                "note2": "ISO certified",
                "note3": "High strength"
            }
        }


class PartUpdateDTO(BaseModel):
    """DTO for updating part specifications"""
    material: Optional[str] = None
    diameter: Optional[str] = None
    thread: Optional[str] = None
    grade: Optional[str] = None
    hardness: Optional[str] = None
    note1: Optional[str] = None
    note2: Optional[str] = None
    note3: Optional[str] = None
