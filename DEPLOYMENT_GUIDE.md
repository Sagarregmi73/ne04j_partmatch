# Deployment Guide

Complete guide for deploying the Part Replacement System to various environments.

## Table of Contents
1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [AWS EC2 Deployment](#aws-ec2-deployment)
4. [Production Best Practices](#production-best-practices)
5. [Monitoring and Logging](#monitoring-and-logging)

---

## Local Development

### Prerequisites
- Python 3.10 or higher
- pip package manager
- Virtual environment tool (venv)
- Database (Neo4j Aura, MongoDB, PostgreSQL, or MySQL)

### Setup Steps

1. **Clone Repository**
```bash
git clone <repository-url>
cd neo4j_partmatch
```

2. **Create Virtual Environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure Environment**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

5. **Run Application**
```bash
# Option 1: Direct Python
python main.py

# Option 2: Uvicorn with reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Option 3: Uvicorn in production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

6. **Access Application**
- API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## Docker Deployment

### Single Container

**Build Image:**
```bash
docker build -t part-replacement:latest .
```

**Run Container:**
```bash
docker run -d \
  --name part-replacement-api \
  -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/uploads:/app/uploads \
  part-replacement:latest
```

**View Logs:**
```bash
docker logs -f part-replacement-api
```

**Stop Container:**
```bash
docker stop part-replacement-api
docker rm part-replacement-api
```

### Docker Compose (Recommended)

**Start All Services:**
```bash
docker-compose up -d
```

**View Logs:**
```bash
docker-compose logs -f app
```

**Stop Services:**
```bash
docker-compose down
```

**Rebuild After Changes:**
```bash
docker-compose up -d --build
```

**Services Included:**
- `app`: FastAPI application (port 8000)
- `redis`: Redis cache (port 6379)
- `mongodb`: MongoDB database (port 27017) - optional
- `postgres`: PostgreSQL database (port 5432) - optional
- `mysql`: MySQL database (port 3306) - optional

---

## AWS EC2 Deployment

### Step 1: Launch EC2 Instance

1. **Choose AMI**: Ubuntu Server 22.04 LTS
2. **Instance Type**: t2.medium or larger (recommended for production)
3. **Configure Security Group**:
   - SSH (22): Your IP only
   - HTTP (80): 0.0.0.0/0 (if using reverse proxy)
   - Custom TCP (8000): 0.0.0.0/0 (API port)

4. **Create and Download Key Pair**

### Step 2: Connect to Instance

```bash
chmod 400 your-key.pem
ssh -i your-key.pem ubuntu@<your-ec2-public-ip>
```

### Step 3: Install Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
sudo apt install docker.io -y
sudo systemctl start docker
sudo systemctl enable docker

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Install Git
sudo apt install git -y
```

### Step 4: Deploy Application

```bash
# Clone repository
git clone <repository-url>
cd neo4j_partmatch

# Configure environment
cp .env.example .env
nano .env  # Edit with production credentials

# Start with Docker Compose
docker-compose up -d

# Verify deployment
docker-compose ps
curl http://localhost:8000
```

### Step 5: Configure Reverse Proxy (Optional but Recommended)

**Install Nginx:**
```bash
sudo apt install nginx -y
```

**Configure Nginx:**
```bash
sudo nano /etc/nginx/sites-available/part-replacement
```

**Add Configuration:**
```nginx
server {
    listen 80;
    server_name your-domain.com;  # Or EC2 public IP

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    client_max_body_size 50M;  # For Excel uploads
}
```

**Enable Configuration:**
```bash
sudo ln -s /etc/nginx/sites-available/part-replacement /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 6: SSL Certificate (Recommended for Production)

**Install Certbot:**
```bash
sudo apt install certbot python3-certbot-nginx -y
```

**Obtain Certificate:**
```bash
sudo certbot --nginx -d your-domain.com
```

**Auto-renewal:**
```bash
sudo certbot renew --dry-run
```

---

## Production Best Practices

### 1. Environment Configuration

**Production .env File:**
```env
# Application
DEBUG=False
APP_NAME=Part Replacement System
APP_VERSION=1.0.0
UPLOAD_DIR=/app/uploads

# Database (use production credentials)
DB_TYPE=neo4j
NEO4J_URI=neo4j+s://production-instance.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=<strong-production-password>

# Security
# Add JWT secret, API keys, etc.
```

### 2. Database Security

**Neo4j Aura:**
- Use strong password (16+ characters, mixed case, numbers, symbols)
- Whitelist only necessary IPs
- Enable audit logging
- Regular backups

**PostgreSQL/MySQL:**
- Disable root remote access
- Create dedicated application user
- Use SSL connections
- Regular backups

### 3. Application Security

**Add Authentication** (example with JWT):
```python
from fastapi import Security
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.get("/protected")
async def protected_route(credentials = Security(security)):
    # Verify JWT token
    pass
```

**Rate Limiting:**
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/api/endpoint")
@limiter.limit("10/minute")
async def limited_endpoint():
    pass
```

### 4. Monitoring

**Health Check Endpoint:**
```bash
# Add to cron for monitoring
*/5 * * * * curl -f http://localhost:8000/health || echo "API Down"
```

**Docker Health Check:**
Add to Dockerfile:
```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1
```

### 5. Logging

**Application Logs:**
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/part-replacement/app.log'),
        logging.StreamHandler()
    ]
)
```

**Docker Logs:**
```bash
# View logs
docker-compose logs -f --tail=100 app

# Configure log rotation in docker-compose.yml
services:
  app:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

### 6. Backups

**Database Backups:**

Neo4j:
```bash
# Automated backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
# Use Neo4j dump or export functionality
# Upload to S3 or backup storage
```

PostgreSQL:
```bash
# Automated backup
pg_dump -U postgres part_replacement > backup_$DATE.sql
```

MongoDB:
```bash
# Automated backup
mongodump --uri="mongodb://localhost:27017" --out=/backups/backup_$DATE
```

**Automate with Cron:**
```bash
0 2 * * * /path/to/backup-script.sh
```

### 7. Performance Tuning

**Uvicorn Workers:**
```bash
# Run with multiple workers (CPU cores * 2 + 1)
uvicorn main:app --workers 4 --host 0.0.0.0 --port 8000
```

**Docker Resource Limits:**
```yaml
services:
  app:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
```

**Database Connection Pooling:**
Already implemented via singleton pattern in `db_factory.py`

### 8. Auto-restart on Failure

**Systemd Service:**
```bash
sudo nano /etc/systemd/system/part-replacement.service
```

```ini
[Unit]
Description=Part Replacement API
After=docker.service
Requires=docker.service

[Service]
WorkingDirectory=/home/ubuntu/neo4j_partmatch
ExecStart=/usr/local/bin/docker-compose up
ExecStop=/usr/local/bin/docker-compose down
Restart=always
User=ubuntu

[Install]
WantedBy=multi-user.target
```

**Enable Service:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable part-replacement
sudo systemctl start part-replacement
```

---

## Monitoring and Logging

### Application Monitoring

**Prometheus Integration:**
```bash
pip install prometheus-fastapi-instrumentator
```

```python
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI()
Instrumentator().instrument(app).expose(app)
```

### Centralized Logging

**ELK Stack (Elasticsearch, Logstash, Kibana):**
- Configure Docker logging driver to send logs to Logstash
- Analyze logs in Kibana

**CloudWatch (AWS):**
```bash
# Install CloudWatch agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
sudo dpkg -i amazon-cloudwatch-agent.deb
```

---

## Troubleshooting

### Docker Issues

**Container Won't Start:**
```bash
docker-compose logs app
docker-compose down
docker-compose up --build
```

**Port Conflict:**
```bash
# Check what's using port 8000
sudo lsof -i :8000
# Kill process or change port in docker-compose.yml
```

### Database Connection Issues

**Neo4j:**
- Verify URI format: `neo4j+s://...` for Aura
- Check IP whitelist in Neo4j Aura
- Test with Neo4j Browser first

**PostgreSQL/MySQL:**
- Verify host, port, username, password
- Check firewall rules
- Test connection: `psql -h host -U user -d database`

### Performance Issues

**Slow API Response:**
- Check database indexes
- Monitor database query performance
- Increase Uvicorn workers
- Add Redis caching

**High Memory Usage:**
- Limit Docker resources
- Check for memory leaks
- Monitor with `docker stats`

---

## Scaling

### Horizontal Scaling

**Multiple API Instances with Load Balancer:**

```nginx
upstream api_backend {
    server 172.17.0.1:8000;
    server 172.17.0.1:8001;
    server 172.17.0.1:8002;
}

server {
    location / {
        proxy_pass http://api_backend;
    }
}
```

**Database Read Replicas:**
- Neo4j: Use read replicas for scalability
- PostgreSQL/MySQL: Set up replication
- MongoDB: Use replica sets

### Vertical Scaling

- Increase EC2 instance size
- Add more CPU/RAM to Docker containers
- Upgrade database tier (Neo4j Aura)

---

## Rollback Procedure

**Rollback Application:**
```bash
# Stop current version
docker-compose down

# Checkout previous version
git checkout <previous-commit>

# Rebuild and start
docker-compose up -d --build
```

**Rollback Database:**
```bash
# Restore from backup
# PostgreSQL example
psql -U postgres part_replacement < backup_YYYYMMDD.sql
```

---

## Support

For deployment issues:
1. Check application logs
2. Verify environment configuration
3. Test database connectivity
4. Review this guide
5. Create GitHub issue with details
