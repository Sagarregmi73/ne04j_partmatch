from typing import Optional
from dataclasses import dataclass
import hashlib


@dataclass
class Part:
    """
    Domain entity representing a part with all specifications.
    
    - id: Short unique identifier (8-char hash based on composite key)
    - composite_key: Full unique key (partnumber + all specs)
    
    The ID is user-friendly for API responses, while composite_key ensures uniqueness.
    """
    partnumber: str
    material: str
    diameter: str
    thread: str
    grade: str
    hardness: str
    note1: Optional[str] = None
    note2: Optional[str] = None
    note3: Optional[str] = None
    id: Optional[str] = None  # Short unique ID (auto-generated if not provided)

    def __post_init__(self):
        """Generate ID from composite key if not provided"""
        if not self.id:
            self.id = self.generate_id()

    def get_composite_key(self) -> str:
        """Generate composite key for unique identification (internal use)"""
        return f"{self.partnumber}|{self.material}|{self.diameter}|{self.thread}|{self.grade}|{self.hardness}|{self.note1 or ''}|{self.note2 or ''}|{self.note3 or ''}"

    def generate_id(self) -> str:
        """Generate short unique ID from composite key (8 characters)"""
        composite = self.get_composite_key()
        hash_obj = hashlib.sha256(composite.encode())
        return hash_obj.hexdigest()[:8]

    def to_dict(self) -> dict:
        """Convert to dictionary (includes both id and composite_key)"""
        return {
            "id": self.id,
            "partnumber": self.partnumber,
            "material": self.material,
            "diameter": self.diameter,
            "thread": self.thread,
            "grade": self.grade,
            "hardness": self.hardness,
            "note1": self.note1,
            "note2": self.note2,
            "note3": self.note3,
            "composite_key": self.get_composite_key()
        }
