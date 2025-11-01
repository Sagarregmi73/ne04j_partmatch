from typing import Optional
from lib.app.adapter.database_adapter import DatabaseAdapter
from core.config import settings


class DatabaseFactory:
    """Factory for creating database adapters based on configuration"""

    _instances = {}

    @staticmethod
    def get_adapter(db_type: Optional[str] = None) -> DatabaseAdapter:
        """
        Get database adapter instance based on db_type.
        Uses singleton pattern to reuse connections.
        Imports adapters lazily to avoid dependency issues.
        """
        if db_type is None:
            db_type = settings.db_type
        
        db_type = db_type.lower()
        
        # Return existing instance if available
        if db_type in DatabaseFactory._instances:
            return DatabaseFactory._instances[db_type]
        
        # Create new adapter instance with lazy imports
        if db_type == "neo4j":
            from lib.app.adapter.neo4j_adapter import Neo4jAdapter
            if not all([settings.neo4j_uri, settings.neo4j_user, settings.neo4j_password]):
                raise ValueError("Neo4j credentials not configured")
            adapter = Neo4jAdapter(
                uri=settings.neo4j_uri,
                user=settings.neo4j_user,
                password=settings.neo4j_password,
                database=settings.neo4j_database
            )
        elif db_type == "mongodb":
            try:
                from lib.app.adapter.mongodb_adapter import MongoDBAdapter
            except ImportError:
                raise ValueError("MongoDB driver not installed. Install with: pip install pymongo==4.10.1")
            if not settings.mongodb_uri:
                raise ValueError("MongoDB URI not configured")
            adapter = MongoDBAdapter(
                uri=settings.mongodb_uri,
                db_name=settings.mongodb_db
            )
        elif db_type == "postgresql":
            try:
                from lib.app.adapter.postgresql_adapter import PostgreSQLAdapter
            except ImportError:
                raise ValueError("PostgreSQL driver not installed. Install with: pip install psycopg[binary]==3.2.3")
            if not all([settings.postgres_host, settings.postgres_user, settings.postgres_password]):
                raise ValueError("PostgreSQL credentials not configured")
            adapter = PostgreSQLAdapter(
                host=settings.postgres_host,
                port=settings.postgres_port,
                user=settings.postgres_user,
                password=settings.postgres_password,
                database=settings.postgres_db
            )
        elif db_type == "mysql":
            try:
                from lib.app.adapter.mysql_adapter import MySQLAdapter
            except ImportError:
                raise ValueError("MySQL driver not installed. Install with: pip install mysql-connector-python==9.1.0")
            if not all([settings.mysql_host, settings.mysql_user, settings.mysql_password]):
                raise ValueError("MySQL credentials not configured")
            adapter = MySQLAdapter(
                host=settings.mysql_host,
                port=settings.mysql_port,
                user=settings.mysql_user,
                password=settings.mysql_password,
                database=settings.mysql_db
            )
        else:
            raise ValueError(f"Unsupported database type: {db_type}")
        
        # Connect and cache
        adapter.connect()
        DatabaseFactory._instances[db_type] = adapter
        return adapter

    @staticmethod
    def close_all():
        """Close all database connections"""
        for adapter in DatabaseFactory._instances.values():
            adapter.disconnect()
        DatabaseFactory._instances.clear()
