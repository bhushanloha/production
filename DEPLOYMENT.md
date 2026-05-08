# Deployment Guide - E-Commerce API

## Overview

This guide covers production deployment of the E-commerce API on cloud platforms (AWS EC2, DigitalOcean, Linode, etc.).

## Table of Contents

1. [Infrastructure Setup](#infrastructure-setup)
2. [Docker & Application](#docker--application)
3. [Database Configuration](#database-configuration)
4. [Nginx & SSL](#nginx--ssl)
5. [Monitoring & Logging](#monitoring--logging)
6. [Backup & Recovery](#backup--recovery)
7. [Scaling](#scaling)

## Infrastructure Setup

### Cloud Provider Selection

| Provider | Cost | Ease | Scalability |
|----------|------|------|------------|
| AWS EC2 | $$ | Medium | Excellent |
| DigitalOcean | $ | Easy | Good |
| Linode | $ | Easy | Good |
| Heroku | $$$ | Very Easy | Limited |

### AWS EC2 Setup

**Step 1: Launch Instance**
- AMI: Ubuntu 20.04 LTS
- Instance Type: t3.medium (2GB RAM, 2 CPU) minimum
- Storage: 20GB gp2
- Security Group:
  - Port 22 (SSH) - restricted to your IP
  - Port 80 (HTTP)
  - Port 443 (HTTPS)

**Step 2: Elastic IP**
```bash
# Allocate Elastic IP and associate with instance
```

**Step 3: Security**
```bash
# Create and download key pair
# Set permissions: chmod 400 key.pem
```

### DigitalOcean Droplet Setup

**Step 1: Create Droplet**
- OS: Ubuntu 20.04 x64
- Size: Basic Plan ($5-12/month)
- Datacenter: Nearest to users
- VPC Network: Enable
- SSH Key: Add your public key

**Step 2: Configure Firewall**
```bash
# Allow SSH, HTTP, HTTPS
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw enable
```

## Docker & Application

### 1. System Dependencies

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y \
    apt-transport-https \
    ca-certificates \
    curl \
    gnupg \
    lsb-release \
    git
```

### 2. Install Docker

```bash
# Add Docker GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Add Docker repository
echo \
  "deb [arch=amd64 signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
```

### 3. Install Docker Compose

```bash
# Download latest release
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# Make executable
sudo chmod +x /usr/local/bin/docker-compose

# Verify
docker-compose --version
```

### 4. Configure Docker Permissions

```bash
# Add user to docker group (optional, for non-root)
sudo usermod -aG docker $USER
newgrp docker
```

### 5. Clone Application

```bash
cd /opt
sudo git clone https://github.com/yourusername/product_api.git
cd product_api
sudo chown -R $USER:$USER .
```

### 6. Production Environment

```bash
# Create production .env
cp .env.example .env

# Generate secure secret key
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Edit .env with production values
nano .env
```

**Production .env template:**
```env
# Django Settings
SECRET_KEY=<generated-key>
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=postgres://user:password@db-host:5432/ecommerce

# Redis
REDIS_URL=redis://redis-host:6379/1

# Static files
DJANGO_STATIC_ROOT=/app/staticfiles

# CORS
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Optional
SENTRY_DSN=<your-sentry-dsn>
```

## Database Configuration

### Option 1: Managed Database (Recommended for Production)

#### AWS RDS PostgreSQL

```bash
# Create RDS instance via AWS Console
# Or use AWS CLI:
aws rds create-db-instance \
    --db-instance-identifier ecommerce-db \
    --db-instance-class db.t3.micro \
    --engine postgres \
    --master-username admin \
    --master-user-password <strong-password> \
    --allocated-storage 20
```

**Update .env:**
```env
DATABASE_URL=postgres://admin:password@rds-endpoint.us-east-1.rds.amazonaws.com:5432/ecommerce
```

#### DigitalOcean Managed Database

```bash
# Create via console or CLI
doctl databases create --engine pg --num-nodes 1 --region nyc1 ecommerce
```

### Option 2: Docker PostgreSQL

```bash
# Use production database service
docker-compose up -d db

# Create database
docker-compose exec db createdb -U postgres ecommerce

# Backup/Restore
docker-compose exec db pg_dump -U postgres ecommerce > backup.sql
docker-compose exec db psql -U postgres ecommerce < backup.sql
```

### Database Initialization

```bash
# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Create sample data (optional)
docker-compose exec web python manage.py shell < scripts/seed_data.py
```

## Nginx & SSL

### 1. Docker Compose Configuration

Update `docker-compose.yml` to mount SSL certificates:

```yaml
nginx:
    image: nginx:stable-alpine
    ports:
      - 80:80
      - 443:443
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./certbot/conf:/etc/letsencrypt:ro  # SSL certs
      - ./certbot/www:/var/www/certbot:ro
      - ./staticfiles:/app/staticfiles
    depends_on:
      - web
```

### 2. Certbot SSL Certificate

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtain certificate (initial)
sudo certbot certonly --standalone \
    -d yourdomain.com \
    -d www.yourdomain.com \
    --email your-email@example.com \
    --agree-tos \
    --non-interactive

# Copy certificates for Docker
sudo mkdir -p certbot/conf
sudo cp -r /etc/letsencrypt/* certbot/conf/
sudo chown -R $USER:$USER certbot/
```

### 3. Nginx Configuration with SSL

**nginx/nginx.conf:**
```nginx
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    # Logging
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';
    access_log /var/log/nginx/access.log main;

    sendfile on;
    keepalive_timeout 65;
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=general_limit:10m rate=30r/s;

    # Upstream
    upstream django_app {
        server web:8000;
    }

    # HTTP to HTTPS redirect
    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;
        
        location /.well-known/acme-challenge/ {
            root /var/www/certbot;
        }
        
        location / {
            return 301 https://$server_name$request_uri;
        }
    }

    # HTTPS server
    server {
        listen 443 ssl http2;
        server_name yourdomain.com www.yourdomain.com;

        # SSL configuration
        ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;
        ssl_prefer_server_ciphers on;
        ssl_session_cache shared:SSL:10m;
        ssl_session_timeout 10m;

        # Security headers
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
        add_header X-Frame-Options DENY always;
        add_header X-Content-Type-Options nosniff always;
        add_header X-XSS-Protection "1; mode=block" always;

        # API rate limiting
        location /api/ {
            limit_req zone=api_limit burst=20 nodelay;
            proxy_pass http://django_app;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_redirect off;
        }

        # Static files
        location /static/ {
            alias /app/staticfiles/;
            expires 30d;
            add_header Cache-Control "public, immutable";
        }

        # Health check (no rate limiting)
        location /api/health/ {
            proxy_pass http://django_app;
            access_log off;
        }

        # Deny admin from public internet
        location /admin/ {
            allow 203.0.113.0;  # Your office IP
            deny all;
        }
    }
}
```

### 4. Auto-Renewal SSL Certificate

```bash
# Create renewal script
cat > /opt/product_api/scripts/renew-ssl.sh << 'EOF'
#!/bin/bash
certbot renew --quiet
cp -r /etc/letsencrypt/* /opt/product_api/certbot/conf/
cd /opt/product_api
docker-compose exec -T nginx nginx -s reload
EOF

chmod +x /opt/product_api/scripts/renew-ssl.sh

# Add to crontab
(crontab -l 2>/dev/null; echo "0 3 * * * /opt/product_api/scripts/renew-ssl.sh") | crontab -
```

## Monitoring & Logging

### 1. Container Logging

```bash
# View logs
docker-compose logs -f web

# View specific container
docker-compose logs -f db

# Clear old logs
docker-compose logs --tail 1000 > logs_backup.txt && docker-compose logs -f --no-log-prefix | head -c 0
```

### 2. Health Checks

```bash
# Configure in docker-compose.yml
healthcheck:
    test: ["CMD", "curl", "-f", "http://localhost:8000/api/health/"]
    interval: 30s
    timeout: 10s
    retries: 3
    start_period: 40s
```

### 3. Prometheus Metrics

```bash
# Access metrics
curl http://localhost:8000/api/metrics/

# Scrape config for Prometheus:
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'ecommerce-api'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/api/metrics/'
```

### 4. Sentry Error Tracking (Optional)

```bash
# Sign up at sentry.io and get DSN

# Add to .env
SENTRY_DSN=https://xxx@sentry.io/xxx

# Add to requirements.txt
sentry-sdk

# Configure in settings.py
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn=env('SENTRY_DSN'),
    integrations=[DjangoIntegration()],
    traces_sample_rate=0.1,
    send_default_pii=False
)
```

## Backup & Recovery

### 1. Automated Database Backups

```bash
# Create backup script
cat > /opt/product_api/scripts/backup-db.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/backups/ecommerce"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup PostgreSQL
docker-compose exec -T db pg_dump -U postgres ecommerce > $BACKUP_DIR/db_$TIMESTAMP.sql

# Compress
gzip $BACKUP_DIR/db_$TIMESTAMP.sql

# Keep only 30 days
find $BACKUP_DIR -name "db_*.sql.gz" -mtime +30 -delete

# Optionally upload to S3
# aws s3 cp $BACKUP_DIR/db_$TIMESTAMP.sql.gz s3://your-bucket/backups/
EOF

chmod +x /opt/product_api/scripts/backup-db.sh

# Schedule daily at 2 AM
(crontab -l 2>/dev/null; echo "0 2 * * * /opt/product_api/scripts/backup-db.sh") | crontab -
```

### 2. S3 Backup

```bash
# Install AWS CLI
sudo apt install -y awscli

# Configure credentials
aws configure

# Add to backup script
aws s3 cp $BACKUP_DIR/db_$TIMESTAMP.sql.gz s3://your-bucket/backups/
```

### 3. Recovery Procedure

```bash
# Restore from backup
gunzip -c /backups/ecommerce/db_20240508_020000.sql.gz | \
    docker-compose exec -T db psql -U postgres ecommerce

# Verify
docker-compose exec db psql -U postgres ecommerce -c "SELECT COUNT(*) FROM catalog_product;"
```

## Scaling

### 1. Horizontal Scaling (Multiple Servers)

```bash
# Load balancer setup (AWS ELB, DigitalOcean LB)
# Point to multiple application instances
# Use RDS for shared database
# Use ElastiCache for shared Redis
```

### 2. Vertical Scaling (Larger Instance)

```bash
# Stop containers
docker-compose down

# Upgrade instance size
# Restart containers
docker-compose up -d
```

### 3. Database Optimization

```bash
# Connection pooling (PgBouncer)
docker run -d \
    --name pgbouncer \
    -e DATABASES_HOST=db \
    -e DATABASES_PORT=5432 \
    -e DATABASES_USER=postgres \
    edoburu/pgbouncer

# Read replicas (AWS RDS)
# Enable multi-AZ for high availability
```

### 4. Caching Layer

```bash
# Implement Redis caching
# Use CloudFront CDN for static files
# Browser caching headers
```

## Troubleshooting

### Container fails to start

```bash
docker-compose logs web
# Check environment variables, database connection
```

### High memory usage

```bash
docker stats
# Reduce worker processes in gunicorn
# Implement database query optimization
```

### SSL certificate issues

```bash
# Check certificate expiry
sudo certbot certificates

# Debug renewal
sudo certbot renew --dry-run

# Manual renewal
sudo certbot renew --force-renewal
```

---

**Last Updated**: May 2026
