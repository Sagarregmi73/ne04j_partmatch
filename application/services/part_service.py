from typing import List, Optional
from lib.app.adapter.database_adapter import DatabaseAdapter
from lib.app.adapter.db_factory import DatabaseFactory
from domain.entities.part import Part
from domain.entities.replacement import Replacement
from domain.dtos.part_dto import PartDTO, PartResponseDTO, PartUpdateDTO
from domain.dtos.replacement_dto import (
    ReplacementDTO,
    ReplacementsListDTO,
    ReplacementResponseDTO,
    DeleteReplacementDTO
)
from core.excel_parser import ExcelParser
import os


class PartService:
    """Business logic for part replacement operations"""

    @staticmethod
    def upload_excel(file_path: str, db_type: str) -> dict:
        """
        Upload and process Excel file.
        Returns summary with parts/replacements created and any errors.
        """
        # Parse Excel
        parts, replacements, errors = ExcelParser.parse_excel(file_path)
        
        # Get database adapter
        adapter = DatabaseFactory.get_adapter(db_type)
        
        # Upload to database
        result = adapter.upload_parts(parts, replacements)
        result["errors"] = errors
        result["total_parts"] = len(parts)
        result["total_replacements"] = len(replacements)
        
        # Clean up file
        if os.path.exists(file_path):
            os.remove(file_path)
        
        return result

    @staticmethod
    def get_replacements(partnumber: str, db_type: str) -> ReplacementsListDTO:
        """Get all bidirectional replacements for a part"""
        adapter = DatabaseFactory.get_adapter(db_type)
        replacements = adapter.get_replacements(partnumber)
        
        replacement_list = [
            ReplacementResponseDTO(
                id=r.get("id"),  # ✅ Added ID field!
                partnumber=r.get("partnumber"),
                material=r.get("material"),
                diameter=r.get("diameter"),
                thread=r.get("thread"),
                grade=r.get("grade"),
                hardness=r.get("hardness"),
                note1=r.get("note1"),
                note2=r.get("note2"),
                note3=r.get("note3"),
                match_type=r.get("match_type")
            )
            for r in replacements
        ]
        
        return ReplacementsListDTO(
            partnumber=partnumber,
            replacements=replacement_list,
            total_count=len(replacement_list)
        )

    @staticmethod
    def create_part(part_dto: PartDTO, db_type: str) -> PartResponseDTO:
        """Create or update a part"""
        adapter = DatabaseFactory.get_adapter(db_type)
        
        part = Part(
            partnumber=part_dto.partnumber,
            material=part_dto.material,
            diameter=part_dto.diameter,
            thread=part_dto.thread,
            grade=part_dto.grade,
            hardness=part_dto.hardness,
            note1=part_dto.note1,
            note2=part_dto.note2,
            note3=part_dto.note3
        )
        
        created_part = adapter.create_part(part)
        part_dict = created_part.to_dict()
        
        return PartResponseDTO(**part_dict)

    @staticmethod
    def get_part(partnumber: str, db_type: str) -> Optional[PartResponseDTO]:
        """Get a part by partnumber"""
        adapter = DatabaseFactory.get_adapter(db_type)
        part = adapter.get_part(partnumber)
        
        if part:
            part_dict = part.to_dict()
            return PartResponseDTO(**part_dict)
        return None

    @staticmethod
    def update_part(partnumber: str, updates: PartUpdateDTO, db_type: str) -> Optional[PartResponseDTO]:
        """Update part specifications"""
        adapter = DatabaseFactory.get_adapter(db_type)
        
        # Filter out None values
        update_dict = {k: v for k, v in updates.model_dump().items() if v is not None}
        
        if not update_dict:
            return PartService.get_part(partnumber, db_type)
        
        updated_part = adapter.update_part(partnumber, update_dict)
        
        if updated_part:
            part_dict = updated_part.to_dict()
            return PartResponseDTO(**part_dict)
        return None

    @staticmethod
    def delete_part(partnumber: str, db_type: str) -> bool:
        """Delete a part and all its relationships"""
        adapter = DatabaseFactory.get_adapter(db_type)
        return adapter.delete_part(partnumber)

    @staticmethod
    def create_replacement(replacement_dto: ReplacementDTO, db_type: str) -> ReplacementDTO:
        """Create or update a replacement edge"""
        adapter = DatabaseFactory.get_adapter(db_type)
        
        replacement = Replacement(
            input_partnumber=replacement_dto.input_partnumber,
            output_partnumber=replacement_dto.output_partnumber,
            match_type=replacement_dto.match_type
        )
        
        adapter.create_replacement(replacement)
        return replacement_dto

    @staticmethod
    def delete_replacement(delete_dto: DeleteReplacementDTO, db_type: str) -> bool:
        """Delete a specific replacement edge"""
        adapter = DatabaseFactory.get_adapter(db_type)
        return adapter.delete_replacement(
            delete_dto.input_partnumber,
            delete_dto.output_partnumber
        )

    @staticmethod
    def health_check(db_type: str) -> dict:
        """Check database health"""
        adapter = DatabaseFactory.get_adapter(db_type)
        return adapter.health_check()
