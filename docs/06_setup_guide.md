# SehatSaathi AI - Setup & Deployment Guide

## Prerequisites

- Python 3.11+
- pip or conda
- PostgreSQL 14+ (production) or SQLite (development)
- Node.js 18+ (for frontend development tools)
- Flutter 3.0+ (for mobile app)
- Docker & Docker Compose (optional, for containerized deployment)

---

## Quick Start (Development)

### 1. Clone and Setup

```bash
# Clone the repository
git clone https://github.com/bhrigu-verma/medical-writing.git
cd pro4

# Create Python virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
nano .env
```

**Required Environment Variables:**
```env
# Application
APP_NAME=SehatSaathi AI API
DEBUG_MODE=true

# Database
DATABASE_URL=sqlite:///./sehat.db

# Security
API_KEY=your-secure-api-key
WHATSAPP_VERIFY_TOKEN=your-webhook-verify-token
WHATSAPP_APP_SECRET=your-app-secret-for-signature

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# Emergency
EMERGENCY_NUMBER=108

# Limits
MAX_TEXT_LENGTH=5000
```

### 3. Run the Server

```bash
# Start development server
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# API will be available at:
# - http://localhost:8000
# - Docs: http://localhost:8000/docs
# - ReDoc: http://localhost:8000/redoc
```

### 4. Run Tests

```bash
cd backend
pytest tests/ -v
```

---

## Production Deployment

### Option 1: Direct Deployment (AWS EC2)

#### 1. Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt install python3.11 python3.11-venv python3.11-dev

# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Install Nginx
sudo apt install nginx

# Install certbot for SSL
sudo apt install certbot python3-certbot-nginx
```

#### 2. Database Setup

```bash
# Create PostgreSQL database
sudo -u postgres psql

CREATE DATABASE sehatsaathi;
CREATE USER sehatsaathi_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE sehatsaathi TO sehatsaathi_user;
\q
```

#### 3. Application Deployment

```bash
# Clone repository
cd /opt
sudo git clone https://github.com/bhrigu-verma/medical-writing.git sehatsaathi
sudo chown -R $USER:$USER /opt/sehatsaathi

# Setup virtual environment
cd /opt/sehatsaathi/backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn

# Create production .env
cat > .env << EOF
APP_NAME=SehatSaathi AI API
DEBUG_MODE=false
DATABASE_URL=postgresql://sehatsaathi_user:secure_password@localhost:5432/sehatsaathi
API_KEY=$(openssl rand -hex 32)
WHATSAPP_VERIFY_TOKEN=$(openssl rand -hex 16)
WHATSAPP_APP_SECRET=your-meta-app-secret
ALLOWED_ORIGINS=https://yourdomain.com
EMERGENCY_NUMBER=108
MAX_TEXT_LENGTH=5000
EOF
```

#### 4. Systemd Service

```bash
sudo cat > /etc/systemd/system/sehatsaathi.service << EOF
[Unit]
Description=SehatSaathi AI API
After=network.target postgresql.service

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/sehatsaathi/backend
Environment="PATH=/opt/sehatsaathi/backend/venv/bin"
ExecStart=/opt/sehatsaathi/backend/venv/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 127.0.0.1:8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable sehatsaathi
sudo systemctl start sehatsaathi
```

#### 5. Nginx Configuration

```bash
sudo cat > /etc/nginx/sites-available/sehatsaathi << EOF
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
    }
    
    # Serve frontend
    location /static {
        alias /opt/sehatsaathi/frontend/web;
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/sehatsaathi /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# Setup SSL
sudo certbot --nginx -d yourdomain.com
```

---

### Option 2: Docker Deployment

#### Dockerfile

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# Copy application
COPY . .

# Run with gunicorn
CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8000"]
```

#### Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  api:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://sehatsaathi:password@db:5432/sehatsaathi
      - DEBUG_MODE=false
    depends_on:
      - db
    restart: always

  db:
    image: postgres:14
    environment:
      - POSTGRES_USER=sehatsaathi
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=sehatsaathi
    volumes:
      - pgdata:/var/lib/postgresql/data
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./frontend/web:/usr/share/nginx/html
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - api
    restart: always

volumes:
  pgdata:
```

```bash
# Deploy
docker-compose up -d

# View logs
docker-compose logs -f api
```

---

### Option 3: AWS ECS/Fargate

See `infra/aws/ecs-task-definition.json` for task definition template.

Key considerations:
- Use AWS RDS for PostgreSQL (Multi-AZ for production)
- Use AWS Secrets Manager for credentials
- Use Application Load Balancer for HTTPS
- Enable CloudWatch logging
- Deploy to `ap-south-1` (Mumbai) for data residency compliance

---

## WhatsApp Integration

### 1. Meta Business Setup

1. Create Meta Business Account at business.facebook.com
2. Create a new App (Business type)
3. Add WhatsApp product to your app
4. Get temporary access token for testing

### 2. Webhook Configuration

1. Go to WhatsApp > Configuration > Webhooks
2. Callback URL: `https://yourdomain.com/api/v1/whatsapp/webhook`
3. Verify Token: Use value from `WHATSAPP_VERIFY_TOKEN`
4. Subscribe to: `messages`

### 3. Production Access

1. Complete Meta app review
2. Get permanent System User Access Token
3. Register phone number for production

---

## ABHA Integration

### 1. ABDM Sandbox

1. Register at sandbox.ndhm.gov.in
2. Get client ID and secret
3. Use sandbox URLs for testing

### 2. Production ABDM

1. Apply for production access at ndhm.gov.in
2. Complete compliance requirements
3. Integrate with production APIs

---

## Flutter Mobile App

### Setup

```bash
cd frontend/flutter

# Get dependencies
flutter pub get

# Run on emulator/device
flutter run

# Build APK
flutter build apk --release

# Build iOS (requires macOS)
flutter build ios --release
```

### Configuration

Update `lib/main.dart`:
```dart
// Development
final String _apiBase = 'http://10.0.2.2:8000/api/v1'; // Android emulator

// Production
final String _apiBase = 'https://api.yourdomain.com/api/v1';
```

---

## Monitoring & Logging

### CloudWatch (AWS)

```python
# Add to requirements.txt
watchtower==3.0.1

# Update main.py
import watchtower
import logging

logging.getLogger().addHandler(
    watchtower.CloudWatchLogHandler(log_group="sehatsaathi")
)
```

### Prometheus Metrics

```python
# Add to requirements.txt
prometheus-fastapi-instrumentator==6.1.0

# Update main.py
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

---

## Backup & Recovery

### Database Backup

```bash
# Create backup script
cat > /opt/scripts/backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR=/opt/backups
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump sehatsaathi | gzip > $BACKUP_DIR/sehatsaathi_$DATE.sql.gz

# Upload to S3 (optional)
aws s3 cp $BACKUP_DIR/sehatsaathi_$DATE.sql.gz s3://your-backup-bucket/

# Keep only last 7 days
find $BACKUP_DIR -name "*.sql.gz" -mtime +7 -delete
EOF

chmod +x /opt/scripts/backup.sh

# Add to cron
echo "0 2 * * * /opt/scripts/backup.sh" | crontab -
```

### Recovery

```bash
# Restore from backup
gunzip -c sehatsaathi_backup.sql.gz | psql sehatsaathi
```

---

## Security Checklist

- [ ] Change all default passwords and tokens
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Set `DEBUG_MODE=false` in production
- [ ] Configure firewall (allow only 80, 443, 22)
- [ ] Enable PostgreSQL SSL connections
- [ ] Set up fail2ban for SSH protection
- [ ] Enable AWS CloudTrail for audit logging
- [ ] Configure WAF rules for API protection
- [ ] Regular security patching schedule
- [ ] PII encryption at rest (RDS encryption)
- [ ] Regular backup verification

---

## Troubleshooting

### Common Issues

**1. Database Connection Error**
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -h localhost -U sehatsaathi_user -d sehatsaathi
```

**2. API Not Responding**
```bash
# Check service status
sudo systemctl status sehatsaathi

# View logs
sudo journalctl -u sehatsaathi -f
```

**3. WhatsApp Webhook Failing**
```bash
# Test webhook manually
curl -X GET "https://yourdomain.com/api/v1/whatsapp/webhook?hub.mode=subscribe&hub.challenge=test&hub.verify_token=your-token"
```

**4. Rate Limiting Issues**
```bash
# Check current limits in config
grep RATE_LIMIT .env

# Increase if needed for high traffic
```

---

## Support

- **Documentation:** `/docs` folder
- **API Reference:** `/docs/05_api_reference.md`
- **Architecture:** `/docs/03_architecture.md`
- **Issues:** GitHub Issues
