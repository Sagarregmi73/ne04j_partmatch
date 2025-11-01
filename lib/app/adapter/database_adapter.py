from abc import ABC, abstractmethod
from typing import List, Optional
from domain.entities.part import Part
from domain.entities.replacement import Replacement, MatchType


class DatabaseAdapter(ABC):
    """
    Abstract interface for database operations.
    Implements SOLID principles with dependency inversion.
    """

    @abstractmethod
    def connect(self) -> None:
        """Establish database connection"""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Close database connection"""
        pass

    @abstractmethod
    def upload_parts(self, parts: List[Part], replacements: List[Replacement]) -> dict:
        """
        Bulk upload parts and replacements from Excel.
        Returns summary statistics.
        """
        pass

    @abstractmethod
    def get_replacements(self, partnumber: str) -> List[dict]:
        """
        Get all bidirectional replacements for a part number.
        Returns list of replacement parts with match types.
        """
        pass

    @abstractmethod
    def create_part(self, part: Part) -> Part:
        """Create or update a part node"""
        pass

    @abstractmethod
    def get_part(self, partnumber: str) -> Optional[Part]:
        """Get a part by partnumber"""
        pass

    @abstractmethod
    def update_part(self, partnumber: str, updates: dict) -> Optional[Part]:
        """Update part specifications"""
        pass

    @abstractmethod
    def delete_part(self, partnumber: str) -> bool:
        """Delete a part and all its relationships"""
        pass

    @abstractmethod
    def create_replacement(self, replacement: Replacement) -> Replacement:
        """Create or update a replacement edge"""
        pass

    @abstractmethod
    def delete_replacement(self, input_partnumber: str, output_partnumber: str) -> bool:
        """Delete a specific replacement edge"""
        pass

    @abstractmethod
    def health_check(self) -> dict:
        """Check database connection health"""
        pass
