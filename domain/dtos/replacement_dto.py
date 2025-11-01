from typing import List, Optional
from pydantic import BaseModel, Field, field_validator
from domain.entities.replacement import MatchType


class ReplacementDTO(BaseModel):
    """Data Transfer Object for Replacement"""
    input_partnumber: str = Field(..., description="Input part number")
    output_partnumber: str = Field(..., description="Output replacement part number")
    match_type: MatchType = Field(..., description="Type of match (perfect/partial)")

    @field_validator('input_partnumber', 'output_partnumber')
    @classmethod
    def validate_partnumbers(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Part number cannot be empty")
        return v.strip()

    @field_validator('match_type')
    @classmethod
    def validate_match_type(cls, v: MatchType) -> MatchType:
        if v == MatchType.NO_MATCH:
            raise ValueError("Cannot create replacement with 'no match' type")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "input_partnumber": "PN12345",
                "output_partnumber": "PN67890",
                "match_type": "perfect"
            }
        }


class ReplacementResponseDTO(BaseModel):
    """Response DTO for replacement with part details"""
    id: Optional[str] = Field(None, description="Unique part ID (auto-generated if missing)")
    partnumber: str
    material: Optional[str] = None
    diameter: Optional[str] = None
    thread: Optional[str] = None
    grade: Optional[str] = None
    hardness: Optional[str] = None
    note1: Optional[str] = None
    note2: Optional[str] = None
    note3: Optional[str] = None
    match_type: MatchType


class ReplacementsListDTO(BaseModel):
    """Response DTO for list of replacements"""
    partnumber: str
    replacements: List[ReplacementResponseDTO]
    total_count: int = Field(..., description="Total number of replacements found")


class DeleteReplacementDTO(BaseModel):
    """DTO for deleting a specific replacement"""
    input_partnumber: str = Field(..., description="Input part number")
    output_partnumber: str = Field(..., description="Output replacement part number")
