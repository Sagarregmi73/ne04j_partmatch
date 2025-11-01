from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    app_name: str = "Part Replacement System"
    app_version: str = "1.0.0"
    debug: bool = True
    upload_dir: str = "./uploads"
    
    # Database type
    db_type: str = "neo4j"  # Options: neo4j, mongodb, postgresql, mysql
    
    # Neo4j
    neo4j_uri: Optional[str] = None
    neo4j_user: Optional[str] = None
    neo4j_password: Optional[str] = None
    neo4j_database: str = "neo4j"  # Default database name
    
    # MongoDB
    mongodb_uri: Optional[str] = None
    mongodb_db: str = "part_replacement"
    
    # PostgreSQL
    postgres_host: Optional[str] = None
    postgres_port: int = 5432
    postgres_user: Optional[str] = None
    postgres_password: Optional[str] = None
    postgres_db: str = "part_replacement"
    
    # MySQL
    mysql_host: Optional[str] = None
    mysql_port: int = 3306
    mysql_user: Optional[str] = None
    mysql_password: Optional[str] = None
    mysql_db: str = "part_replacement"
    
    # Redis (optional)
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    
    # Celery (optional)
    celery_broker_url: Optional[str] = None
    celery_result_backend: Optional[str] = None

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
