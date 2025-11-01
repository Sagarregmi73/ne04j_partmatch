from typing import List, Optional
from neo4j import GraphDatabase, Driver
from lib.app.adapter.database_adapter import DatabaseAdapter
from domain.entities.part import Part
from domain.entities.replacement import Replacement, MatchType


class Neo4jAdapter(DatabaseAdapter):
    """Neo4j database adapter for graph-based part replacement system"""

    def __init__(self, uri: str, user: str, password: str, database: str = "neo4j"):
        self.uri = uri
        self.user = user
        self.password = password
        self.database = database
        self.driver: Optional[Driver] = None

    def connect(self) -> None:
        """Establish Neo4j connection"""
        self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
        # Verify connection
        self.driver.verify_connectivity()
        # Create indexes for performance
        self._create_indexes()

    def disconnect(self) -> None:
        """Close Neo4j connection"""
        if self.driver:
            self.driver.close()
            self.driver = None

    def _create_indexes(self) -> None:
        """Create indexes and constraints"""
        with self.driver.session(database=self.database) as session:
            # Create constraint on composite key
            session.run("""
                CREATE CONSTRAINT part_composite_key IF NOT EXISTS
                FOR (p:Part) REQUIRE p.composite_key IS UNIQUE
            """)
            # Create index on partnumber for fast lookups
            session.run("""
                CREATE INDEX part_partnumber IF NOT EXISTS
                FOR (p:Part) ON (p.partnumber)
            """)

    def upload_parts(self, parts: List[Part], replacements: List[Replacement]) -> dict:
        """Bulk upload parts and replacements"""
        parts_created = 0
        replacements_created = 0
        
        with self.driver.session(database=self.database) as session:
            # Create parts
            for part in parts:
                query = """
                MERGE (p:Part {composite_key: $composite_key})
                ON CREATE SET
                    p.id = $id,
                    p.partnumber = $partnumber,
                    p.material = $material,
                    p.diameter = $diameter,
                    p.thread = $thread,
                    p.grade = $grade,
                    p.hardness = $hardness,
                    p.note1 = $note1,
                    p.note2 = $note2,
                    p.note3 = $note3
                ON MATCH SET
                    p.id = $id,
                    p.material = $material,
                    p.diameter = $diameter,
                    p.thread = $thread,
                    p.grade = $grade,
                    p.hardness = $hardness,
                    p.note1 = $note1,
                    p.note2 = $note2,
                    p.note3 = $note3
                RETURN p
                """
                result = session.run(query, **part.to_dict())
                if result.single():
                    parts_created += 1
            
            # Create replacements (bidirectional)
            for replacement in replacements:
                query = """
                MATCH (input:Part {partnumber: $input_partnumber})
                MATCH (output:Part {partnumber: $output_partnumber})
                MERGE (input)-[r:REPLACEMENT]->(output)
                ON CREATE SET r.match_type = $match_type
                ON MATCH SET r.match_type = $match_type
                RETURN r
                """
                result = session.run(
                    query,
                    input_partnumber=replacement.input_partnumber,
                    output_partnumber=replacement.output_partnumber,
                    match_type=replacement.match_type.value
                )
                if result.single():
                    replacements_created += 1
        
        return {
            "parts_created": parts_created,
            "replacements_created": replacements_created
        }

    def get_replacements(self, partnumber: str) -> List[dict]:
        """Get bidirectional replacements"""
        import hashlib
        
        with self.driver.session(database=self.database) as session:
            query = """
            MATCH (p:Part {partnumber: $partnumber})
            OPTIONAL MATCH (p)-[r:REPLACEMENT]-(replacement:Part)
            RETURN replacement, r.match_type as match_type
            """
            result = session.run(query, partnumber=partnumber)
            
            replacements = []
            for record in result:
                if record["replacement"]:
                    replacement_node = record["replacement"]
                    
                    # Get ID from Neo4j (may be None for old data)
                    part_id = replacement_node.get("id")
                    
                    # ALWAYS generate ID if missing or None
                    if part_id is None or part_id == "":
                        # Get all fields, convert None to empty string
                        pn = replacement_node.get("partnumber")
                        pn = str(pn) if pn is not None else ""
                        
                        mat = replacement_node.get("material")
                        mat = str(mat) if mat is not None else ""
                        
                        dia = replacement_node.get("diameter")
                        dia = str(dia) if dia is not None else ""
                        
                        thr = replacement_node.get("thread")
                        thr = str(thr) if thr is not None else ""
                        
                        grd = replacement_node.get("grade")
                        grd = str(grd) if grd is not None else ""
                        
                        hrd = replacement_node.get("hardness")
                        hrd = str(hrd) if hrd is not None else ""
                        
                        n1 = replacement_node.get("note1")
                        n1 = str(n1) if n1 is not None else ""
                        
                        n2 = replacement_node.get("note2")
                        n2 = str(n2) if n2 is not None else ""
                        
                        n3 = replacement_node.get("note3")
                        n3 = str(n3) if n3 is not None else ""
                        
                        # Create composite key
                        composite = f"{pn}|{mat}|{dia}|{thr}|{grd}|{hrd}|{n1}|{n2}|{n3}"
                        
                        # Generate 8-char hash ID
                        hash_obj = hashlib.sha256(composite.encode('utf-8'))
                        part_id = hash_obj.hexdigest()[:8]
                        
                        # Debug logging
                        print(f"[DEBUG] Generated ID for {pn}: {part_id}")
                        print(f"[DEBUG] Composite: {composite}")
                    
                    # Build replacement dict
                    replacement_dict = {
                        "id": part_id,
                        "partnumber": replacement_node.get("partnumber"),
                        "material": replacement_node.get("material"),
                        "diameter": replacement_node.get("diameter"),
                        "thread": replacement_node.get("thread"),
                        "grade": replacement_node.get("grade"),
                        "hardness": replacement_node.get("hardness"),
                        "note1": replacement_node.get("note1"),
                        "note2": replacement_node.get("note2"),
                        "note3": replacement_node.get("note3"),
                        "match_type": record["match_type"]
                    }
                    
                    replacements.append(replacement_dict)
            
            return replacements

    def create_part(self, part: Part) -> Part:
        """Create or update a part"""
        with self.driver.session(database=self.database) as session:
            query = """
            MERGE (p:Part {composite_key: $composite_key})
            ON CREATE SET
                p.id = $id,
                p.partnumber = $partnumber,
                p.material = $material,
                p.diameter = $diameter,
                p.thread = $thread,
                p.grade = $grade,
                p.hardness = $hardness,
                p.note1 = $note1,
                p.note2 = $note2,
                p.note3 = $note3
            ON MATCH SET
                p.id = $id,
                p.material = $material,
                p.diameter = $diameter,
                p.thread = $thread,
                p.grade = $grade,
                p.hardness = $hardness,
                p.note1 = $note1,
                p.note2 = $note2,
                p.note3 = $note3
            RETURN p
            """
            session.run(query, **part.to_dict())
            return part

    def get_part(self, partnumber: str) -> Optional[Part]:
        """Get a part by partnumber"""
        with self.driver.session(database=self.database) as session:
            query = """
            MATCH (p:Part {partnumber: $partnumber})
            RETURN p
            LIMIT 1
            """
            result = session.run(query, partnumber=partnumber)
            record = result.single()
            
            if record:
                node = record["p"]
                return Part(
                    id=node.get("id"),
                    partnumber=node.get("partnumber"),
                    material=node.get("material"),
                    diameter=node.get("diameter"),
                    thread=node.get("thread"),
                    grade=node.get("grade"),
                    hardness=node.get("hardness"),
                    note1=node.get("note1"),
                    note2=node.get("note2"),
                    note3=node.get("note3")
                )
            return None

    def update_part(self, partnumber: str, updates: dict) -> Optional[Part]:
        """Update part specifications"""
        with self.driver.session(database=self.database) as session:
            # Build SET clause dynamically
            set_clauses = [f"p.{key} = ${key}" for key in updates.keys()]
            set_clause = ", ".join(set_clauses)
            
            query = f"""
            MATCH (p:Part {{partnumber: $partnumber}})
            SET {set_clause}
            RETURN p
            """
            result = session.run(query, partnumber=partnumber, **updates)
            record = result.single()
            
            if record:
                node = record["p"]
                return Part(
                    id=node.get("id"),
                    partnumber=node.get("partnumber"),
                    material=node.get("material"),
                    diameter=node.get("diameter"),
                    thread=node.get("thread"),
                    grade=node.get("grade"),
                    hardness=node.get("hardness"),
                    note1=node.get("note1"),
                    note2=node.get("note2"),
                    note3=node.get("note3")
                )
            return None

    def delete_part(self, partnumber: str) -> bool:
        """Delete a part and all its relationships"""
        with self.driver.session(database=self.database) as session:
            query = """
            MATCH (p:Part {partnumber: $partnumber})
            DETACH DELETE p
            RETURN count(p) as deleted
            """
            result = session.run(query, partnumber=partnumber)
            record = result.single()
            return record["deleted"] > 0 if record else False

    def create_replacement(self, replacement: Replacement) -> Replacement:
        """Create or update a replacement edge"""
        with self.driver.session(database=self.database) as session:
            query = """
            MATCH (input:Part {partnumber: $input_partnumber})
            MATCH (output:Part {partnumber: $output_partnumber})
            MERGE (input)-[r:REPLACEMENT]->(output)
            ON CREATE SET r.match_type = $match_type
            ON MATCH SET r.match_type = $match_type
            RETURN r
            """
            session.run(
                query,
                input_partnumber=replacement.input_partnumber,
                output_partnumber=replacement.output_partnumber,
                match_type=replacement.match_type.value
            )
            return replacement

    def delete_replacement(self, input_partnumber: str, output_partnumber: str) -> bool:
        """Delete a specific replacement edge"""
        with self.driver.session(database=self.database) as session:
            query = """
            MATCH (input:Part {partnumber: $input_partnumber})-[r:REPLACEMENT]-(output:Part {partnumber: $output_partnumber})
            DELETE r
            RETURN count(r) as deleted
            """
            result = session.run(
                query,
                input_partnumber=input_partnumber,
                output_partnumber=output_partnumber
            )
            record = result.single()
            return record["deleted"] > 0 if record else False

    def health_check(self) -> dict:
        """Check database health"""
        try:
            with self.driver.session(database=self.database) as session:
                result = session.run("RETURN 1 as health")
                result.single()
                return {"status": "healthy", "database": "neo4j"}
        except Exception as e:
            return {"status": "unhealthy", "database": "neo4j", "error": str(e)}
