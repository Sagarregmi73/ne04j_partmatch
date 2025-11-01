# Part Replacement System

A production-ready, multi-database part replacement system built with FastAPI, supporting Neo4j (graph), MongoDB (document), PostgreSQL, and MySQL databases. Features Excel upload parsing, bidirectional replacement search, and full Docker containerization.

## 🚀 Features

- **Multi-Database Support**: Dynamically switch between Neo4j, MongoDB, PostgreSQL, and MySQL
- **Excel-Driven Workflow**: Upload Excel files to bulk import parts and replacements
- **Graph-Based Replacements**: Bidirectional many-to-many replacement relationships
- **Composite Key System**: Prevents duplicates using partnumber + specifications
- **RESTful API**: Complete CRUD operations for parts and replacements
- **Docker Ready**: Fully containerized with docker-compose support
- **SOLID Architecture**: Clean separation with adapters, services, and domain layers

## 📋 Prerequisites

- Python 3.10+
- Docker & Docker Compose (optional, for containerized deployment)
- Database access (Neo4j Aura, MongoDB, PostgreSQL, or MySQL)

## 🛠️ Installation

### Local Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd neo4j_partmatch
```

2. **Create virtual environment**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

5. **Run the application**
```bash
python main.py
# Or use uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Docker Setup

1. **Build and run with Docker Compose**
```bash
docker-compose up --build
```

2. **Or build standalone Docker image**
```bash
docker build -t part-replacement .
docker run -p 8000:8000 --env-file .env part-replacement
```

## 📊 Excel File Format

Upload Excel files with the following structure:

| Row | Content |
|-----|---------|
| 1   | Headers (for display only) |
| 2   | Labels: `input_partnumber`, `output_partnumber`, `match`, `material`, `diameter`, `thread`, `grade`, `hardness`, `note1`, `note2`, `note3` |
| 3+  | Data rows with actual values |

### Example:

```
Row 1: Part Number | Replacement | Match | Material | Diameter | Thread | Grade | Hardness | Note 1 | Note 2 | Note 3
Row 2: input_partnumber | output_partnumber | match | material | diameter | thread | grade | hardness | note1 | note2 | note3
Row 3: PN12345 | PN67890 | perfect | Steel | 10mm | M10 | 8.8 | HRC35 | Zinc | ISO | High
```

**Match Types:**
- `perfect` - Creates REPLACEMENT edge with match_type=perfect
- `partial` - Creates REPLACEMENT edge with match_type=partial
- `no match` - Creates parts but NO replacement edge

## 🔌 API Endpoints

### Health Check
```http
GET /health?db_type=neo4j
```

### Excel Upload
```http
POST /upload_excel?db_type=neo4j
Content-Type: multipart/form-data
Body: Excel file
```

### Get Replacements (Bidirectional)
```http
GET /replacements/{partnumber}?db_type=neo4j
```

### Create/Update Part
```http
POST /part/?db_type=neo4j
Content-Type: application/json
{
  "partnumber": "PN12345",
  "material": "Steel",
  "diameter": "10mm",
  "thread": "M10",
  "grade": "8.8",
  "hardness": "HRC35",
  "note1": "Optional note"
}
```

### Get Part
```http
GET /part/{partnumber}?db_type=neo4j
```

### Update Part
```http
PUT /part/{partnumber}?db_type=neo4j
Content-Type: application/json
{
  "material": "Aluminum",
  "note1": "Updated note"
}
```

### Delete Part
```http
DELETE /part/{partnumber}?db_type=neo4j
```

### Create/Update Replacement
```http
POST /replacement/?db_type=neo4j
Content-Type: application/json
{
  "input_partnumber": "PN12345",
  "output_partnumber": "PN67890",
  "match_type": "perfect"
}
```

### Delete Replacement
```http
DELETE /replacement/?db_type=neo4j
Content-Type: application/json
{
  "input_partnumber": "PN12345",
  "output_partnumber": "PN67890"
}
```

## 🗄️ Database Configuration

### Neo4j (Primary - Graph Database)
```env
DB_TYPE=neo4j
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
```

### MongoDB (Document Database)
```env
DB_TYPE=mongodb
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=part_replacement
```

### PostgreSQL (Relational Database)
```env
DB_TYPE=postgresql
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=part_replacement
```

### MySQL (Relational Database)
```env
DB_TYPE=mysql
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=mysql
MYSQL_DB=part_replacement
```

## 🏗️ Architecture

```
neo4j_partmatch/
├── main.py                      # FastAPI application entry point
├── core/                        # Core utilities
│   ├── config.py               # Settings and configuration
│   └── excel_parser.py         # Excel file parsing logic
├── domain/                      # Domain layer
│   ├── entities/               # Business entities
│   │   ├── part.py            # Part entity
│   │   └── replacement.py     # Replacement entity
│   └── dtos/                   # Data Transfer Objects
│       ├── part_dto.py        # Part DTOs
│       └── replacement_dto.py # Replacement DTOs
├── lib/app/adapter/            # Adapter layer (Persistence)
│   ├── database_adapter.py    # Abstract interface
│   ├── neo4j_adapter.py       # Neo4j implementation
│   ├── mongodb_adapter.py     # MongoDB implementation
│   ├── postgresql_adapter.py  # PostgreSQL implementation
│   ├── mysql_adapter.py       # MySQL implementation
│   └── db_factory.py          # Factory pattern for DB selection
├── application/services/       # Business logic layer
│   └── part_service.py        # Part service
├── docker/                     # Docker configuration
├── tests/                      # Test suite
└── uploads/                    # Excel file uploads (temporary)
```

## 🔍 Key Design Patterns

1. **Adapter Pattern**: Database adapters implement unified interface
2. **Factory Pattern**: Dynamic database selection via `db_factory.py`
3. **Repository Pattern**: Separation of data access logic
4. **DTO Pattern**: Data transfer between layers
5. **Dependency Injection**: Service layer depends on abstractions
6. **SOLID Principles**: Clean, maintainable, extensible code

## 🧪 Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_api.py
```

## 📦 Deployment

### AWS EC2 Deployment

1. **Launch EC2 instance** (Ubuntu 20.04+)

2. **Install Docker and Docker Compose**
```bash
sudo apt update
sudo apt install docker.io docker-compose -y
sudo systemctl start docker
sudo systemctl enable docker
```

3. **Clone repository and configure**
```bash
git clone <repository-url>
cd neo4j_partmatch
cp .env.example .env
nano .env  # Edit with your credentials
```

4. **Run with Docker Compose**
```bash
sudo docker-compose up -d
```

5. **Configure security group** to allow inbound traffic on port 8000

### Environment Variables for Production

```env
# Production settings
DEBUG=False
DB_TYPE=neo4j
NEO4J_URI=neo4j+s://your-production-instance.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=<strong-password>
```

## 🔐 Security Best Practices

1. **Never commit `.env` file** - Contains sensitive credentials
2. **Use strong passwords** for all database connections
3. **Enable SSL/TLS** for database connections (Neo4j Aura uses this by default)
4. **Restrict API access** using API keys or JWT tokens (extend as needed)
5. **Validate all inputs** - DTOs use Pydantic for validation
6. **Use Docker secrets** in production instead of environment variables

## 📈 Performance Optimization

- **Database Indexes**: Automatically created on `partnumber` and `composite_key`
- **Connection Pooling**: Singleton pattern for database adapters
- **Batch Operations**: Excel upload uses bulk inserts
- **Caching**: Redis support ready (optional)
- **Async Tasks**: Celery support ready (optional)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Troubleshooting

### Connection Issues

**Neo4j Connection Failed**
```bash
# Verify credentials and URI
# Ensure Neo4j Aura instance is running
# Check if IP is whitelisted in Neo4j Aura
```

**MongoDB Connection Failed**
```bash
# Check if MongoDB is running
sudo systemctl status mongodb
# Verify connection string
```

### Docker Issues

**Port Already in Use**
```bash
# Change port in docker-compose.yml
ports:
  - "8001:8000"  # Use different external port
```

**Permission Denied**
```bash
# Add user to docker group
sudo usermod -aG docker $USER
# Restart shell
```

## 📞 Support

For issues and questions:
- Create an issue in the repository
- Check existing documentation
- Review API documentation at `http://localhost:8000/docs`

## 🎯 Roadmap

- [ ] JWT Authentication
- [ ] Role-based access control
- [ ] Advanced search and filtering
- [ ] Bulk export functionality
- [ ] React/Angular frontend
- [ ] GraphQL API support
- [ ] Redis caching implementation
- [ ] Celery async task processing
- [ ] Audit logging
- [ ] Multi-tenant support
