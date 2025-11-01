# Quick Start Guide

Get the Part Replacement System running in 5 minutes.

## Prerequisites

- Python 3.10+ installed
- Neo4j Aura account (free tier available at https://neo4j.com/cloud/aura/)
- OR any other supported database (MongoDB, PostgreSQL, MySQL)

## Step 1: Get Database Credentials

### Neo4j Aura (Recommended for Quick Start)

1. Go to https://neo4j.com/cloud/aura/
2. Create free account and database
3. Save your connection URI, username, and password
4. Example URI: `neo4j+s://xxxxx.databases.neo4j.io`

### Alternative: Local MongoDB
```bash
docker run -d -p 27017:27017 mongo:latest
```

## Step 2: Clone and Configure

```bash
# Clone repository
git clone <repository-url>
cd neo4j_partmatch

# Copy environment template
cp .env.example .env

# Edit .env with your credentials
# Windows: notepad .env
# Linux/Mac: nano .env
```

**Minimal .env Configuration for Neo4j:**
```env
DB_TYPE=neo4j
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password
```

## Step 3: Run Application

### Option A: Quick Start Script (Recommended)

**Windows:**
```bash
run.bat
```

**Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

### Option B: Manual Start

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

### Option C: Docker (No Python Required)

```bash
# Copy .env first
cp .env.example .env
# Edit .env with your credentials

# Run with Docker Compose
docker-compose up -d
```

## Step 4: Verify Installation

Open your browser to:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs

You should see the welcome message and Swagger documentation.

## Step 5: Test with Sample Data

### Create First Part (via Swagger UI)

1. Go to http://localhost:8000/docs
2. Find `POST /part/` endpoint
3. Click "Try it out"
4. Use this sample data:
```json
{
  "partnumber": "PN12345",
  "material": "Steel",
  "diameter": "10mm",
  "thread": "M10",
  "grade": "8.8",
  "hardness": "HRC35",
  "note1": "Test part"
}
```
5. Click "Execute"
6. Should return 200 status with created part

### Create Replacement Part

```json
{
  "partnumber": "PN67890",
  "material": "Steel",
  "diameter": "10mm",
  "thread": "M10",
  "grade": "8.8",
  "hardness": "HRC35",
  "note1": "Replacement part"
}
```

### Link Replacement

1. Find `POST /replacement/` endpoint
2. Use this data:
```json
{
  "input_partnumber": "PN12345",
  "output_partnumber": "PN67890",
  "match_type": "perfect"
}
```

### Query Replacements

1. Find `GET /replacements/{partnumber}` endpoint
2. Enter `PN12345` as partnumber
3. Should return `PN67890` as replacement

## Step 6: Upload Excel File

### Create Sample Excel

Create an Excel file with this structure:

**Row 1 (Headers):**
```
Part Number | Replacement | Match | Material | Diameter | Thread | Grade | Hardness | Note 1 | Note 2 | Note 3
```

**Row 2 (Labels):**
```
input_partnumber | output_partnumber | match | material | diameter | thread | grade | hardness | note1 | note2 | note3
```

**Row 3+ (Data):**
```
PN001 | PN002 | perfect | Steel | 10mm | M10 | 8.8 | HRC35 | Zinc | ISO | High
PN001 | PN003 | partial | Steel | 12mm | M12 | 10.9 | HRC40 | Black | ISO | Higher
PN004 | PN005 | perfect | Aluminum | 8mm | M8 | 6.8 | HRC30 | Anodized | | 
```

### Upload via Swagger UI

1. Go to http://localhost:8000/docs
2. Find `POST /upload_excel` endpoint
3. Click "Try it out"
4. Click "Choose File" and select your Excel
5. Click "Execute"
6. Check response for summary of created parts/replacements

## Common Issues

### Issue: "Connection refused"
**Solution:** Check database credentials in `.env`

### Issue: "Module not found"
**Solution:** Activate virtual environment and run `pip install -r requirements.txt`

### Issue: "Port 8000 already in use"
**Solution:** 
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### Issue: "Neo4j connection failed"
**Solution:**
- Verify URI starts with `neo4j+s://` for Aura
- Check username and password
- Verify database is running in Neo4j Aura console

### Issue: Excel upload fails
**Solution:**
- Verify Row 2 has correct labels (lowercase, underscore-separated)
- Check all required fields are filled
- Review error messages in response

## Next Steps

✅ **You're all set!** Your Part Replacement System is running.

### Learn More:
- 📖 **Full Documentation**: See `README.md`
- 🔌 **API Reference**: See `API_DOCUMENTATION.md`
- 📊 **Excel Guide**: See `EXCEL_TEMPLATE_GUIDE.md`
- 🚀 **Deployment**: See `DEPLOYMENT_GUIDE.md`

### Try These Features:
1. Switch databases: Change `DB_TYPE` in `.env` to `mongodb`, `postgresql`, or `mysql`
2. Explore bidirectional search: Query any part and see all its replacements
3. Update parts: Use `PUT /part/{partnumber}` to modify specifications
4. Batch operations: Upload large Excel files with hundreds of parts

### Develop Further:
- Add authentication (JWT, API keys)
- Implement caching with Redis
- Create a React frontend
- Add advanced search filters
- Set up monitoring and logging

## Support

Need help?
- Check `/docs` endpoint for interactive API testing
- Review error messages - they're descriptive
- See troubleshooting sections in main README
- Check logs: `docker-compose logs -f app`

## Stopping the Application

**If using run script:**
- Press `Ctrl+C`

**If using Docker:**
```bash
docker-compose down
```

**Deactivate virtual environment:**
```bash
deactivate
```

---

**🎉 Congratulations!** You have a working multi-database part replacement system with Excel upload support.
