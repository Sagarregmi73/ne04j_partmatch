from dataclasses import dataclass
from enum import Enum


class MatchType(str, Enum):
    """Match types for replacement relationships"""
    PERFECT = "perfect"
    PARTIAL = "partial"
    NO_MATCH = "no match"


@dataclass
class Replacement:
    """
    Domain entity representing a replacement relationship between two parts.
    Supports bidirectional many-to-many relationships.
    """
    input_partnumber: str
    output_partnumber: str
    match_type: MatchType

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "input_partnumber": self.input_partnumber,
            "output_partnumber": self.output_partnumber,
            "match_type": self.match_type.value
        }
