from typing import List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
from lib.app.adapter.database_adapter import DatabaseAdapter
from domain.entities.part import Part
from domain.entities.replacement import Replacement, MatchType


class PostgreSQLAdapter(DatabaseAdapter):
    """PostgreSQL adapter for relational part replacement system"""

    def __init__(self, host: str, port: int, user: str, password: str, database: str):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.connection = None

    def connect(self) -> None:
        """Establish PostgreSQL connection"""
        self.connection = psycopg2.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=self.database
        )
        self._create_tables()

    def disconnect(self) -> None:
        """Close PostgreSQL connection"""
        if self.connection:
            self.connection.close()
            self.connection = None

    def _create_tables(self) -> None:
        """Create tables if they don't exist"""
        with self.connection.cursor() as cursor:
            # Parts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS parts (
                    composite_key VARCHAR(500) PRIMARY KEY,
                    partnumber VARCHAR(100) NOT NULL,
                    material VARCHAR(100) NOT NULL,
                    diameter VARCHAR(100) NOT NULL,
                    thread VARCHAR(100) NOT NULL,
                    grade VARCHAR(100) NOT NULL,
                    hardness VARCHAR(100) NOT NULL,
                    note1 VARCHAR(255),
                    note2 VARCHAR(255),
                    note3 VARCHAR(255)
                )
            """)
            
            # Index on partnumber
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_parts_partnumber ON parts(partnumber)
            """)
            
            # Replacements table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS replacements (
                    id SERIAL PRIMARY KEY,
                    input_partnumber VARCHAR(100) NOT NULL,
                    output_partnumber VARCHAR(100) NOT NULL,
                    match_type VARCHAR(20) NOT NULL,
                    UNIQUE(input_partnumber, output_partnumber)
                )
            """)
            
            # Index on replacements
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_replacements_input ON replacements(input_partnumber)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_replacements_output ON replacements(output_partnumber)
            """)
            
            self.connection.commit()

    def upload_parts(self, parts: List[Part], replacements: List[Replacement]) -> dict:
        """Bulk upload parts and replacements"""
        parts_created = 0
        replacements_created = 0
        
        with self.connection.cursor() as cursor:
            # Insert/update parts
            for part in parts:
                part_dict = part.to_dict()
                cursor.execute("""
                    INSERT INTO parts (composite_key, partnumber, material, diameter, thread, grade, hardness, note1, note2, note3)
                    VALUES (%(composite_key)s, %(partnumber)s, %(material)s, %(diameter)s, %(thread)s, %(grade)s, %(hardness)s, %(note1)s, %(note2)s, %(note3)s)
                    ON CONFLICT (composite_key) DO UPDATE SET
                        material = EXCLUDED.material,
                        diameter = EXCLUDED.diameter,
                        thread = EXCLUDED.thread,
                        grade = EXCLUDED.grade,
                        hardness = EXCLUDED.hardness,
                        note1 = EXCLUDED.note1,
                        note2 = EXCLUDED.note2,
                        note3 = EXCLUDED.note3
                """, part_dict)
                parts_created += 1
            
            # Insert/update replacements
            for replacement in replacements:
                cursor.execute("""
                    INSERT INTO replacements (input_partnumber, output_partnumber, match_type)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (input_partnumber, output_partnumber) DO UPDATE SET
                        match_type = EXCLUDED.match_type
                """, (replacement.input_partnumber, replacement.output_partnumber, replacement.match_type.value))
                replacements_created += 1
            
            self.connection.commit()
        
        return {
            "parts_created": parts_created,
            "replacements_created": replacements_created
        }

    def get_replacements(self, partnumber: str) -> List[dict]:
        """Get bidirectional replacements"""
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("""
                SELECT p.*, r.match_type
                FROM replacements r
                JOIN parts p ON r.output_partnumber = p.partnumber
                WHERE r.input_partnumber = %s
                UNION
                SELECT p.*, r.match_type
                FROM replacements r
                JOIN parts p ON r.input_partnumber = p.partnumber
                WHERE r.output_partnumber = %s
            """, (partnumber, partnumber))
            
            results = cursor.fetchall()
            return [dict(row) for row in results]

    def create_part(self, part: Part) -> Part:
        """Create or update a part"""
        with self.connection.cursor() as cursor:
            part_dict = part.to_dict()
            cursor.execute("""
                INSERT INTO parts (composite_key, partnumber, material, diameter, thread, grade, hardness, note1, note2, note3)
                VALUES (%(composite_key)s, %(partnumber)s, %(material)s, %(diameter)s, %(thread)s, %(grade)s, %(hardness)s, %(note1)s, %(note2)s, %(note3)s)
                ON CONFLICT (composite_key) DO UPDATE SET
                    material = EXCLUDED.material,
                    diameter = EXCLUDED.diameter,
                    thread = EXCLUDED.thread,
                    grade = EXCLUDED.grade,
                    hardness = EXCLUDED.hardness,
                    note1 = EXCLUDED.note1,
                    note2 = EXCLUDED.note2,
                    note3 = EXCLUDED.note3
            """, part_dict)
            self.connection.commit()
        return part

    def get_part(self, partnumber: str) -> Optional[Part]:
        """Get a part by partnumber"""
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute("SELECT * FROM parts WHERE partnumber = %s LIMIT 1", (partnumber,))
            row = cursor.fetchone()
            if row:
                return Part(
                    partnumber=row["partnumber"],
                    material=row["material"],
                    diameter=row["diameter"],
                    thread=row["thread"],
                    grade=row["grade"],
                    hardness=row["hardness"],
                    note1=row.get("note1"),
                    note2=row.get("note2"),
                    note3=row.get("note3")
                )
        return None

    def update_part(self, partnumber: str, updates: dict) -> Optional[Part]:
        """Update part specifications"""
        if not updates:
            return self.get_part(partnumber)
        
        with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
            set_clauses = [f"{key} = %s" for key in updates.keys()]
            set_clause = ", ".join(set_clauses)
            values = list(updates.values()) + [partnumber]
            
            cursor.execute(f"""
                UPDATE parts SET {set_clause}
                WHERE partnumber = %s
                RETURNING *
            """, values)
            
            row = cursor.fetchone()
            self.connection.commit()
            
            if row:
                return Part(
                    partnumber=row["partnumber"],
                    material=row["material"],
                    diameter=row["diameter"],
                    thread=row["thread"],
                    grade=row["grade"],
                    hardness=row["hardness"],
                    note1=row.get("note1"),
                    note2=row.get("note2"),
                    note3=row.get("note3")
                )
        return None

    def delete_part(self, partnumber: str) -> bool:
        """Delete a part and all its relationships"""
        with self.connection.cursor() as cursor:
            # Delete replacements
            cursor.execute("""
                DELETE FROM replacements
                WHERE input_partnumber = %s OR output_partnumber = %s
            """, (partnumber, partnumber))
            
            # Delete part
            cursor.execute("DELETE FROM parts WHERE partnumber = %s", (partnumber,))
            deleted = cursor.rowcount
            self.connection.commit()
            return deleted > 0

    def create_replacement(self, replacement: Replacement) -> Replacement:
        """Create or update a replacement edge"""
        with self.connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO replacements (input_partnumber, output_partnumber, match_type)
                VALUES (%s, %s, %s)
                ON CONFLICT (input_partnumber, output_partnumber) DO UPDATE SET
                    match_type = EXCLUDED.match_type
            """, (replacement.input_partnumber, replacement.output_partnumber, replacement.match_type.value))
            self.connection.commit()
        return replacement

    def delete_replacement(self, input_partnumber: str, output_partnumber: str) -> bool:
        """Delete a specific replacement edge"""
        with self.connection.cursor() as cursor:
            cursor.execute("""
                DELETE FROM replacements
                WHERE input_partnumber = %s AND output_partnumber = %s
            """, (input_partnumber, output_partnumber))
            deleted = cursor.rowcount
            self.connection.commit()
            return deleted > 0

    def health_check(self) -> dict:
        """Check database health"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                return {"status": "healthy", "database": "postgresql"}
        except Exception as e:
            return {"status": "unhealthy", "database": "postgresql", "error": str(e)}
