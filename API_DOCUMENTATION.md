# API Documentation

Complete API reference for the Part Replacement System.

## Base URL
```
http://localhost:8000
```

## Interactive Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Authentication
Currently, no authentication is required. For production, implement JWT or API key authentication.

## Query Parameters

All endpoints support the `db_type` query parameter to dynamically select the database:

```
?db_type=neo4j       # Use Neo4j (graph database)
?db_type=mongodb     # Use MongoDB (document database)
?db_type=postgresql  # Use PostgreSQL (relational database)
?db_type=mysql       # Use MySQL (relational database)
```

If not provided, uses the default from `.env` file.

---

## Endpoints

### 1. Root / Health

#### GET /
Get API information and available endpoints.

**Response:**
```json
{
  "message": "Welcome to Part Replacement System",
  "version": "1.0.0",
  "default_db": "neo4j",
  "endpoints": {
    "upload": "/upload_excel",
    "replacements": "/replacements/{partnumber}",
    "part": "/part/",
    "replacement": "/replacement/",
    "health": "/health"
  }
}
```

#### GET /health
Check API and database health status.

**Query Parameters:**
- `db_type` (optional): Database to check

**Response:**
```json
{
  "api": "healthy",
  "database": {
    "status": "healthy",
    "database": "neo4j"
  }
}
```

---

### 2. Excel Upload

#### POST /upload_excel
Upload Excel file to bulk import parts and replacements.

**Query Parameters:**
- `db_type` (optional): Target database

**Request:**
- Content-Type: `multipart/form-data`
- Body: Excel file (.xlsx or .xls)

**Excel Format:**
- Row 1: Headers (display only)
- Row 2: Labels (`input_partnumber`, `output_partnumber`, `match`, `material`, `diameter`, `thread`, `grade`, `hardness`, `note1`, `note2`, `note3`)
- Row 3+: Data rows

**Response:**
```json
{
  "message": "Excel file processed successfully",
  "database": "neo4j",
  "summary": {
    "parts_created": 150,
    "replacements_created": 75,
    "total_parts": 150,
    "total_replacements": 75,
    "errors": []
  }
}
```

**Error Responses:**
- `400`: Invalid file format or data validation error
- `500`: Processing error

---

### 3. Parts Management

#### POST /part/
Create or update a part.

**Query Parameters:**
- `db_type` (optional): Target database

**Request Body:**
```json
{
  "partnumber": "PN12345",
  "material": "Steel",
  "diameter": "10mm",
  "thread": "M10",
  "grade": "8.8",
  "hardness": "HRC35",
  "note1": "Zinc plated",
  "note2": "ISO certified",
  "note3": "High strength"
}
```

**Response:**
```json
{
  "partnumber": "PN12345",
  "material": "Steel",
  "diameter": "10mm",
  "thread": "M10",
  "grade": "8.8",
  "hardness": "HRC35",
  "note1": "Zinc plated",
  "note2": "ISO certified",
  "note3": "High strength",
  "composite_key": "PN12345|Steel|10mm|M10|8.8|HRC35|Zinc plated|ISO certified|High strength"
}
```

**Validation:**
- `partnumber`: Required, non-empty string
- `material`: Required, non-empty string
- `diameter`: Required, non-empty string
- `thread`: Required, non-empty string
- `grade`: Required, non-empty string
- `hardness`: Required, non-empty string
- `note1`, `note2`, `note3`: Optional strings

---

#### GET /part/{partnumber}
Get a part by part number.

**Path Parameters:**
- `partnumber`: Part number to retrieve

**Query Parameters:**
- `db_type` (optional): Database to query

**Response:**
```json
{
  "partnumber": "PN12345",
  "material": "Steel",
  "diameter": "10mm",
  "thread": "M10",
  "grade": "8.8",
  "hardness": "HRC35",
  "note1": "Zinc plated",
  "note2": "ISO certified",
  "note3": "High strength",
  "composite_key": "PN12345|Steel|10mm|M10|8.8|HRC35|Zinc plated|ISO certified|High strength"
}
```

**Error Responses:**
- `404`: Part not found

---

#### PUT /part/{partnumber}
Update part specifications.

**Path Parameters:**
- `partnumber`: Part number to update

**Query Parameters:**
- `db_type` (optional): Target database

**Request Body:**
```json
{
  "material": "Aluminum",
  "diameter": "12mm",
  "note1": "Updated coating"
}
```

*Note: Only include fields to update. Omitted fields remain unchanged.*

**Response:**
```json
{
  "partnumber": "PN12345",
  "material": "Aluminum",
  "diameter": "12mm",
  "thread": "M10",
  "grade": "8.8",
  "hardness": "HRC35",
  "note1": "Updated coating",
  "note2": "ISO certified",
  "note3": "High strength",
  "composite_key": "PN12345|Aluminum|12mm|M10|8.8|HRC35|Updated coating|ISO certified|High strength"
}
```

**Error Responses:**
- `404`: Part not found

---

#### DELETE /part/{partnumber}
Delete a part and all its replacement relationships.

**Path Parameters:**
- `partnumber`: Part number to delete

**Query Parameters:**
- `db_type` (optional): Target database

**Response:**
```json
{
  "message": "Part 'PN12345' deleted successfully",
  "database": "neo4j"
}
```

**Error Responses:**
- `404`: Part not found

---

### 4. Replacement Management

#### GET /replacements/{partnumber}
Get all bidirectional replacement parts for a given part number.

**Path Parameters:**
- `partnumber`: Part number to find replacements for

**Query Parameters:**
- `db_type` (optional): Database to query

**Response:**
```json
{
  "partnumber": "PN12345",
  "replacements": [
    {
      "partnumber": "PN67890",
      "material": "Steel",
      "diameter": "10mm",
      "thread": "M10",
      "grade": "8.8",
      "hardness": "HRC35",
      "note1": "Alternative supplier",
      "note2": null,
      "note3": null,
      "match_type": "perfect"
    },
    {
      "partnumber": "PN11111",
      "material": "Steel",
      "diameter": "10mm",
      "thread": "M10",
      "grade": "10.9",
      "hardness": "HRC40",
      "note1": "Higher grade",
      "note2": null,
      "note3": null,
      "match_type": "partial"
    }
  ],
  "total_count": 2
}
```

**Notes:**
- Returns both directions: where partnumber is input OR output
- Includes both `perfect` and `partial` matches
- Does not include "no match" relationships

---

#### POST /replacement/
Create or update a replacement relationship.

**Query Parameters:**
- `db_type` (optional): Target database

**Request Body:**
```json
{
  "input_partnumber": "PN12345",
  "output_partnumber": "PN67890",
  "match_type": "perfect"
}
```

**Match Types:**
- `perfect`: Exact replacement
- `partial`: Partial match with some differences

**Response:**
```json
{
  "input_partnumber": "PN12345",
  "output_partnumber": "PN67890",
  "match_type": "perfect"
}
```

**Validation:**
- Both parts must exist before creating replacement
- Cannot use `"no match"` as match_type
- `match_type` must be either `"perfect"` or `"partial"`

**Error Responses:**
- `400`: Validation error (e.g., using "no match")
- `500`: Database error (e.g., parts don't exist)

---

#### DELETE /replacement/
Delete a specific replacement relationship.

**Query Parameters:**
- `db_type` (optional): Target database

**Request Body:**
```json
{
  "input_partnumber": "PN12345",
  "output_partnumber": "PN67890"
}
```

**Response:**
```json
{
  "message": "Replacement deleted successfully",
  "input_partnumber": "PN12345",
  "output_partnumber": "PN67890",
  "database": "neo4j"
}
```

**Notes:**
- Deletes the relationship, not the parts
- Parts remain in the database

**Error Responses:**
- `404`: Replacement not found

---

## Error Handling

All endpoints return consistent error responses:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common HTTP Status Codes

- `200`: Success
- `400`: Bad Request (validation error, invalid input)
- `404`: Not Found (resource doesn't exist)
- `500`: Internal Server Error (database error, processing error)
- `503`: Service Unavailable (database connection failed)

---

## Rate Limiting

Currently not implemented. For production:
- Implement rate limiting per IP address
- Use Redis for distributed rate limiting
- Consider API key-based quotas

---

## Examples

### cURL Examples

**Upload Excel:**
```bash
curl -X POST "http://localhost:8000/upload_excel?db_type=neo4j" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@parts_data.xlsx"
```

**Get Replacements:**
```bash
curl -X GET "http://localhost:8000/replacements/PN12345?db_type=neo4j" \
  -H "accept: application/json"
```

**Create Part:**
```bash
curl -X POST "http://localhost:8000/part/?db_type=neo4j" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "partnumber": "PN12345",
    "material": "Steel",
    "diameter": "10mm",
    "thread": "M10",
    "grade": "8.8",
    "hardness": "HRC35"
  }'
```

**Delete Part:**
```bash
curl -X DELETE "http://localhost:8000/part/PN12345?db_type=neo4j" \
  -H "accept: application/json"
```

### Python Requests Examples

```python
import requests

BASE_URL = "http://localhost:8000"

# Upload Excel
with open("parts_data.xlsx", "rb") as f:
    response = requests.post(
        f"{BASE_URL}/upload_excel?db_type=neo4j",
        files={"file": f}
    )
print(response.json())

# Get Replacements
response = requests.get(
    f"{BASE_URL}/replacements/PN12345?db_type=neo4j"
)
print(response.json())

# Create Part
part_data = {
    "partnumber": "PN12345",
    "material": "Steel",
    "diameter": "10mm",
    "thread": "M10",
    "grade": "8.8",
    "hardness": "HRC35"
}
response = requests.post(
    f"{BASE_URL}/part/?db_type=neo4j",
    json=part_data
)
print(response.json())
```

---

## Database-Specific Notes

### Neo4j
- Uses Cypher queries
- Creates indexes on `composite_key` and `partnumber`
- Bidirectional relationships via graph traversal
- Best for complex relationship queries

### MongoDB
- Document-based storage
- Separate collections for parts and replacements
- Bidirectional search via two queries
- Best for flexible schema and scalability

### PostgreSQL
- Relational tables with foreign keys
- Uses UNION for bidirectional search
- ACID compliance
- Best for transactional consistency

### MySQL
- Similar to PostgreSQL
- Uses InnoDB engine for transactions
- ON DUPLICATE KEY UPDATE for upserts
- Best for traditional relational workflows

---

## Versioning

API Version: 1.0.0

Future versions will use URL versioning:
- `/v1/part/`
- `/v2/part/`

---

## Support

- Interactive API docs: `http://localhost:8000/docs`
- OpenAPI spec: `http://localhost:8000/openapi.json`
- GitHub Issues: [Link to your repository]
