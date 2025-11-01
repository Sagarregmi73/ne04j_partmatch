# Project Structure

Comprehensive overview of the Part Replacement System architecture and file organization.

## Directory Tree

```
neo4j_partmatch/
│
├── main.py                          # FastAPI application entry point
├── requirements.txt                 # Python dependencies
├── Dockerfile                       # Docker container configuration
├── docker-compose.yml              # Multi-container orchestration
├── .env.example                    # Environment variables template
├── .gitignore                      # Git ignore rules
├── .dockerignore                   # Docker ignore rules
│
├── run.sh                          # Linux/Mac startup script
├── run.bat                         # Windows startup script
│
├── README.md                       # Main documentation
├── QUICK_START.md                  # Quick start guide
├── API_DOCUMENTATION.md            # API reference
├── DEPLOYMENT_GUIDE.md             # Deployment instructions
├── EXCEL_TEMPLATE_GUIDE.md         # Excel format guide
├── PROJECT_STRUCTURE.md            # This file
│
├── core/                           # Core utilities and configuration
│   ├── __init__.py
│   ├── config.py                   # Application settings (Pydantic)
│   └── excel_parser.py             # Excel parsing and validation
│
├── domain/                         # Domain layer (business entities)
│   ├── __init__.py
│   │
│   ├── entities/                   # Core business entities
│   │   ├── __init__.py
│   │   ├── part.py                 # Part entity with composite key
│   │   └── replacement.py          # Replacement entity with match types
│   │
│   └── dtos/                       # Data Transfer Objects
│       ├── __init__.py
│       ├── part_dto.py             # Part DTOs (create, update, response)
│       └── replacement_dto.py      # Replacement DTOs
│
├── lib/                            # Infrastructure layer
│   ├── __init__.py
│   │
│   └── app/
│       ├── __init__.py
│       │
│       └── adapter/                # Database adapters (persistence)
│           ├── __init__.py
│           ├── database_adapter.py # Abstract interface (ABC)
│           ├── neo4j_adapter.py    # Neo4j graph implementation
│           ├── mongodb_adapter.py  # MongoDB document implementation
│           ├── postgresql_adapter.py # PostgreSQL relational implementation
│           ├── mysql_adapter.py    # MySQL relational implementation
│           └── db_factory.py       # Factory for adapter selection
│
├── application/                    # Application layer (business logic)
│   ├── __init__.py
│   │
│   └── services/                   # Business logic services
│       ├── __init__.py
│       └── part_service.py         # Part and replacement operations
│
├── tests/                          # Test suite
│   ├── __init__.py
│   ├── test_api.py                 # API endpoint tests
│   └── test_excel_parser.py        # Excel parser tests
│
└── uploads/                        # Temporary Excel upload storage
    └── .gitkeep                    # Keep directory in git
```

## Layer Architecture

### 1. Presentation Layer (`main.py`)
**Responsibility:** HTTP request/response handling

- FastAPI application setup
- Route definitions
- Request validation (Pydantic)
- Response formatting
- Error handling
- Dependency injection

**Key Components:**
- `@app.post("/upload_excel")` - Excel upload endpoint
- `@app.get("/replacements/{partnumber}")` - Get replacements
- `@app.post("/part/")` - Create/update part
- `@app.delete("/part/{partnumber}")` - Delete part
- `@app.post("/replacement/")` - Create replacement edge

### 2. Application Layer (`application/`)
**Responsibility:** Business logic orchestration

- **`services/part_service.py`**
  - Coordinates operations between presentation and domain
  - Handles Excel processing workflow
  - Converts between DTOs and entities
  - Delegates to database adapters
  - No direct database access

**Methods:**
- `upload_excel()` - Parse and upload Excel data
- `get_replacements()` - Retrieve bidirectional replacements
- `create_part()` - Create/update part
- `delete_part()` - Remove part and relationships
- `create_replacement()` - Create replacement edge
- `delete_replacement()` - Remove specific edge

### 3. Domain Layer (`domain/`)
**Responsibility:** Core business rules and data structures

#### Entities (`domain/entities/`)
Pure business objects with no external dependencies.

- **`part.py`**
  - `Part` class with specifications
  - Composite key generation
  - Business validation rules
  
- **`replacement.py`**
  - `Replacement` class
  - `MatchType` enum (PERFECT, PARTIAL, NO_MATCH)
  - Relationship rules

#### DTOs (`domain/dtos/`)
Data transfer between layers with validation.

- **`part_dto.py`**
  - `PartDTO` - Input validation
  - `PartResponseDTO` - Output with composite key
  - `PartUpdateDTO` - Partial updates
  
- **`replacement_dto.py`**
  - `ReplacementDTO` - Create replacement
  - `ReplacementResponseDTO` - Replacement with part details
  - `ReplacementsListDTO` - List response
  - `DeleteReplacementDTO` - Delete specific edge

### 4. Infrastructure Layer (`lib/app/adapter/`)
**Responsibility:** External system integration (databases)

#### Database Adapter Pattern

**Abstract Interface (`database_adapter.py`):**
```python
class DatabaseAdapter(ABC):
    @abstractmethod
    def connect() -> None
    @abstractmethod
    def upload_parts() -> dict
    @abstractmethod
    def get_replacements() -> List[dict]
    # ... other methods
```

**Implementations:**
- **Neo4j** - Graph database with Cypher queries
- **MongoDB** - Document database with collections
- **PostgreSQL** - Relational with tables and joins
- **MySQL** - Relational with similar structure

**Factory Pattern (`db_factory.py`):**
- Singleton instances for connection pooling
- Dynamic selection based on `db_type` parameter
- Lazy initialization

### 5. Core Layer (`core/`)
**Responsibility:** Cross-cutting concerns

- **`config.py`**
  - Pydantic Settings for environment variables
  - Database configuration
  - Application settings
  
- **`excel_parser.py`**
  - Parse Excel structure (openpyxl)
  - Validate row data
  - Extract parts and replacements
  - Error collection

## Design Patterns

### 1. Adapter Pattern
**Purpose:** Unified interface for multiple databases

```
Application Layer
       ↓
DatabaseAdapter (Interface)
       ↓
├── Neo4jAdapter
├── MongoDBAdapter
├── PostgreSQLAdapter
└── MySQLAdapter
```

### 2. Factory Pattern
**Purpose:** Dynamic database selection

```python
adapter = DatabaseFactory.get_adapter(db_type="neo4j")
```

### 3. Repository Pattern
**Purpose:** Separate data access from business logic

```
Service → Adapter → Database
```

### 4. DTO Pattern
**Purpose:** Data transfer with validation

```
Request → DTO (validate) → Entity → Adapter → Database
Database → Adapter → Entity → DTO → Response
```

### 5. Dependency Injection
**Purpose:** Loose coupling

```python
def endpoint(db_type: str = Depends(get_db_type)):
    adapter = DatabaseFactory.get_adapter(db_type)
```

## SOLID Principles

### Single Responsibility
- Each class has one reason to change
- `ExcelParser` only parses Excel
- `PartService` only handles business logic
- Adapters only handle database operations

### Open/Closed
- Add new databases without modifying existing code
- Extend `DatabaseAdapter` interface
- Add new adapter implementation

### Liskov Substitution
- Any `DatabaseAdapter` can replace another
- All implement same interface
- Application code doesn't know which DB is used

### Interface Segregation
- `DatabaseAdapter` has focused methods
- Clients only depend on methods they use

### Dependency Inversion
- High-level modules depend on abstractions
- `PartService` depends on `DatabaseAdapter` (abstract)
- Not on concrete implementations

## Data Flow

### Upload Excel Flow
```
1. User uploads Excel file
   ↓
2. FastAPI saves to /uploads
   ↓
3. PartService.upload_excel()
   ↓
4. ExcelParser.parse_excel()
   ↓
5. Create Part and Replacement entities
   ↓
6. DatabaseFactory.get_adapter(db_type)
   ↓
7. Adapter.upload_parts(parts, replacements)
   ↓
8. Database operations (create nodes/docs/rows and edges)
   ↓
9. Return summary to user
   ↓
10. Clean up uploaded file
```

### Get Replacements Flow
```
1. GET /replacements/{partnumber}?db_type=neo4j
   ↓
2. PartService.get_replacements(partnumber, db_type)
   ↓
3. DatabaseFactory.get_adapter(db_type)
   ↓
4. Adapter.get_replacements(partnumber)
   ↓
5. Database query (bidirectional search)
   ↓
6. Convert to ReplacementResponseDTO
   ↓
7. Return ReplacementsListDTO with count
```

## Database Schemas

### Neo4j (Graph)
```
(:Part {
  composite_key: String (unique),
  partnumber: String (indexed),
  material: String,
  diameter: String,
  thread: String,
  grade: String,
  hardness: String,
  note1: String,
  note2: String,
  note3: String
})

(:Part)-[:REPLACEMENT {match_type: String}]->(:Part)
```

### MongoDB (Document)
```javascript
// parts collection
{
  _id: ObjectId,
  composite_key: String (unique index),
  partnumber: String (index),
  material: String,
  diameter: String,
  thread: String,
  grade: String,
  hardness: String,
  note1: String,
  note2: String,
  note3: String
}

// replacements collection
{
  _id: ObjectId,
  input_partnumber: String (index),
  output_partnumber: String (index),
  match_type: String
}
```

### PostgreSQL/MySQL (Relational)
```sql
CREATE TABLE parts (
  composite_key VARCHAR(500) PRIMARY KEY,
  partnumber VARCHAR(100) NOT NULL,
  material VARCHAR(100) NOT NULL,
  diameter VARCHAR(100) NOT NULL,
  thread VARCHAR(100) NOT NULL,
  grade VARCHAR(100) NOT NULL,
  hardness VARCHAR(100) NOT NULL,
  note1 VARCHAR(255),
  note2 VARCHAR(255),
  note3 VARCHAR(255),
  INDEX idx_partnumber (partnumber)
);

CREATE TABLE replacements (
  id SERIAL PRIMARY KEY,
  input_partnumber VARCHAR(100) NOT NULL,
  output_partnumber VARCHAR(100) NOT NULL,
  match_type VARCHAR(20) NOT NULL,
  UNIQUE(input_partnumber, output_partnumber),
  INDEX idx_input (input_partnumber),
  INDEX idx_output (output_partnumber)
);
```

## Configuration

### Environment Variables (.env)
```
DB_TYPE=neo4j                    # Default database
NEO4J_URI=...                    # Neo4j connection
NEO4J_USER=...                   # Neo4j username
NEO4J_PASSWORD=...               # Neo4j password
MONGODB_URI=...                  # MongoDB connection
POSTGRES_HOST=...                # PostgreSQL host
MYSQL_HOST=...                   # MySQL host
UPLOAD_DIR=./uploads             # Upload directory
DEBUG=True                       # Debug mode
```

### Dependencies (requirements.txt)
- **FastAPI** - Web framework
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation
- **openpyxl** - Excel parsing
- **neo4j** - Neo4j driver
- **pymongo** - MongoDB driver
- **psycopg2** - PostgreSQL driver
- **mysql-connector-python** - MySQL driver

## Testing

### Test Structure
```
tests/
├── test_api.py           # Integration tests for endpoints
├── test_excel_parser.py  # Unit tests for Excel parsing
└── test_adapters.py      # (Future) Adapter tests
```

### Running Tests
```bash
# All tests
pytest

# With coverage
pytest --cov=. --cov-report=html

# Specific file
pytest tests/test_api.py -v
```

## Docker Configuration

### Dockerfile
- Base: `python:3.10-slim`
- Installs system dependencies
- Copies code and installs Python packages
- Exposes port 8000
- Runs with Uvicorn

### docker-compose.yml
- **app**: FastAPI application
- **redis**: Optional caching
- **mongodb**: Optional local DB
- **postgres**: Optional local DB
- **mysql**: Optional local DB

## Extension Points

### Adding New Database
1. Create new adapter: `lib/app/adapter/newdb_adapter.py`
2. Extend `DatabaseAdapter` interface
3. Implement all abstract methods
4. Add to `db_factory.py`
5. Update configuration in `core/config.py`

### Adding Authentication
1. Add JWT/API key library to requirements
2. Create middleware in `main.py`
3. Add authentication dependency
4. Protect endpoints

### Adding Caching
1. Implement Redis adapter in `core/cache.py`
2. Add caching to `PartService` methods
3. Configure cache invalidation

### Adding Frontend
1. Create `/frontend` directory
2. Build React/Angular/Vue app
3. Serve static files from FastAPI
4. Or deploy separately and configure CORS

## Performance Considerations

### Database Indexes
- Automatically created on connection
- `composite_key` (unique)
- `partnumber` (non-unique)
- `input_partnumber` and `output_partnumber` (replacements)

### Connection Pooling
- Singleton pattern in `db_factory.py`
- Reuses connections across requests

### Async Operations
- FastAPI is async-ready
- Database operations currently synchronous
- Can convert to async with aineo4j, motor, asyncpg

## Security Considerations

### Current
- Input validation (Pydantic)
- No SQL injection (parameterized queries)
- File type validation (Excel only)

### Recommended Additions
- JWT authentication
- API rate limiting
- HTTPS in production
- Environment variable encryption
- Audit logging

## Maintenance

### Logs
- Application logs: stdout/stderr
- Docker logs: `docker-compose logs -f`
- Production: Configure structured logging

### Backups
- Neo4j: Use dump/export
- MongoDB: Use mongodump
- PostgreSQL/MySQL: Use pg_dump/mysqldump
- Automate with cron jobs

### Updates
- Check `requirements.txt` for outdated packages
- Test in development before production
- Use semantic versioning

---

**This structure follows clean architecture principles with clear separation of concerns, making the system maintainable, testable, and extensible.**
