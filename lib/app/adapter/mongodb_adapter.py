from typing import List, Optional
from pymongo import MongoClient
from lib.app.adapter.database_adapter import DatabaseAdapter
from domain.entities.part import Part
from domain.entities.replacement import Replacement, MatchType


class MongoDBAdapter(DatabaseAdapter):
    """MongoDB adapter for document-based part replacement system"""

    def __init__(self, uri: str, db_name: str):
        self.uri = uri
        self.db_name = db_name
        self.client: Optional[MongoClient] = None
        self.db = None

    def connect(self) -> None:
        """Establish MongoDB connection"""
        self.client = MongoClient(self.uri)
        self.db = self.client[self.db_name]
        # Create indexes
        self._create_indexes()

    def disconnect(self) -> None:
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            self.client = None
            self.db = None

    def _create_indexes(self) -> None:
        """Create indexes for performance"""
        self.db.parts.create_index("composite_key", unique=True)
        self.db.parts.create_index("partnumber")
        self.db.replacements.create_index([("input_partnumber", 1), ("output_partnumber", 1)])

    def upload_parts(self, parts: List[Part], replacements: List[Replacement]) -> dict:
        """Bulk upload parts and replacements"""
        parts_created = 0
        replacements_created = 0
        
        # Insert/update parts
        for part in parts:
            part_dict = part.to_dict()
            self.db.parts.update_one(
                {"composite_key": part_dict["composite_key"]},
                {"$set": part_dict},
                upsert=True
            )
            parts_created += 1
        
        # Insert/update replacements
        for replacement in replacements:
            replacement_dict = replacement.to_dict()
            self.db.replacements.update_one(
                {
                    "input_partnumber": replacement_dict["input_partnumber"],
                    "output_partnumber": replacement_dict["output_partnumber"]
                },
                {"$set": replacement_dict},
                upsert=True
            )
            replacements_created += 1
        
        return {
            "parts_created": parts_created,
            "replacements_created": replacements_created
        }

    def get_replacements(self, partnumber: str) -> List[dict]:
        """Get bidirectional replacements"""
        replacements = []
        
        # Find where partnumber is input
        forward_replacements = self.db.replacements.find({"input_partnumber": partnumber})
        for repl in forward_replacements:
            part = self.db.parts.find_one({"partnumber": repl["output_partnumber"]})
            if part:
                part["match_type"] = repl["match_type"]
                part.pop("_id", None)
                replacements.append(part)
        
        # Find where partnumber is output (bidirectional)
        backward_replacements = self.db.replacements.find({"output_partnumber": partnumber})
        for repl in backward_replacements:
            part = self.db.parts.find_one({"partnumber": repl["input_partnumber"]})
            if part:
                part["match_type"] = repl["match_type"]
                part.pop("_id", None)
                replacements.append(part)
        
        return replacements

    def create_part(self, part: Part) -> Part:
        """Create or update a part"""
        part_dict = part.to_dict()
        self.db.parts.update_one(
            {"composite_key": part_dict["composite_key"]},
            {"$set": part_dict},
            upsert=True
        )
        return part

    def get_part(self, partnumber: str) -> Optional[Part]:
        """Get a part by partnumber"""
        part_doc = self.db.parts.find_one({"partnumber": partnumber})
        if part_doc:
            return Part(
                partnumber=part_doc["partnumber"],
                material=part_doc["material"],
                diameter=part_doc["diameter"],
                thread=part_doc["thread"],
                grade=part_doc["grade"],
                hardness=part_doc["hardness"],
                note1=part_doc.get("note1"),
                note2=part_doc.get("note2"),
                note3=part_doc.get("note3")
            )
        return None

    def update_part(self, partnumber: str, updates: dict) -> Optional[Part]:
        """Update part specifications"""
        result = self.db.parts.find_one_and_update(
            {"partnumber": partnumber},
            {"$set": updates},
            return_document=True
        )
        if result:
            return Part(
                partnumber=result["partnumber"],
                material=result["material"],
                diameter=result["diameter"],
                thread=result["thread"],
                grade=result["grade"],
                hardness=result["hardness"],
                note1=result.get("note1"),
                note2=result.get("note2"),
                note3=result.get("note3")
            )
        return None

    def delete_part(self, partnumber: str) -> bool:
        """Delete a part and all its relationships"""
        # Delete part
        result = self.db.parts.delete_one({"partnumber": partnumber})
        # Delete related replacements
        self.db.replacements.delete_many({
            "$or": [
                {"input_partnumber": partnumber},
                {"output_partnumber": partnumber}
            ]
        })
        return result.deleted_count > 0

    def create_replacement(self, replacement: Replacement) -> Replacement:
        """Create or update a replacement edge"""
        replacement_dict = replacement.to_dict()
        self.db.replacements.update_one(
            {
                "input_partnumber": replacement_dict["input_partnumber"],
                "output_partnumber": replacement_dict["output_partnumber"]
            },
            {"$set": replacement_dict},
            upsert=True
        )
        return replacement

    def delete_replacement(self, input_partnumber: str, output_partnumber: str) -> bool:
        """Delete a specific replacement edge"""
        result = self.db.replacements.delete_one({
            "input_partnumber": input_partnumber,
            "output_partnumber": output_partnumber
        })
        return result.deleted_count > 0

    def health_check(self) -> dict:
        """Check database health"""
        try:
            self.client.admin.command('ping')
            return {"status": "healthy", "database": "mongodb"}
        except Exception as e:
            return {"status": "unhealthy", "database": "mongodb", "error": str(e)}
