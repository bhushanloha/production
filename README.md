# E-Commerce API - Production Ready Django REST Framework

A clean architecture, production-ready Django REST Framework E-commerce API with comprehensive authentication, authorization, CRUD operations, pagination, filtering, search, caching, monitoring, and deployment infrastructure.

## 🎯 Features

- ✅ Clean Architecture with separation of concerns
- ✅ JWT Authentication with Simple JWT
- ✅ Role-based Authorization (User, Admin)
- ✅ CRUD Operations for Products, Orders, and Users
- ✅ Advanced Filtering, Search, and Pagination
- ✅ Redis Caching for Products
- ✅ Rate Limiting with DRF Throttling
- ✅ Comprehensive Error Handling
- ✅ Request/Response Logging
- ✅ Health Check & Metrics Endpoints
- ✅ API Documentation with Swagger/ReDoc
- ✅ PostgreSQL/MySQL Database Support
- ✅ Docker & Docker Compose Setup
- ✅ Nginx Reverse Proxy
- ✅ Comprehensive Test Suite with Factories
- ✅ CI/CD Pipeline with GitHub Actions
- ✅ Production Deployment Guide

## 📁 Project Structure

```
product_api/
├── src/
│   ├── config/              # Django configuration
│   │   ├── settings.py      # Main settings
│   │   ├── urls.py          # URL routing
│   │   ├── asgi.py          # ASGI application
│   │   └── wsgi.py          # WSGI application
│   ├── core/                # Shared utilities
│   │   ├── exceptions.py    # Custom exceptions
│   │   ├── middleware.py    # Request logging
│   │   ├── pagination.py    # Pagination config
│   │   ├── throttling.py    # Rate limiting
│   │   ├── permissions.py   # Custom permissions
│   │   ├── health.py        # Health check endpoint
│   │   └── monitoring.py    # Metrics endpoint
│   └── apps/                # Django applications
│       ├── accounts/        # User management
│       ├── catalog/         # Products & categories
│       └── orders/          # Orders management
├── tests/                   # Test suite
│   ├── conftest.py          # Pytest fixtures
│   ├── factories.py         # Factory Boy factories
│   ├── test_accounts.py     # Account tests
│   ├── test_catalog.py      # Catalog tests
│   ├── test_orders.py       # Order tests
│   └── test_core.py         # Core tests
├── nginx/                   # Nginx configuration
├── .github/workflows/       # CI/CD pipelines
├── manage.py                # Django management
├── requirements.txt         # Python dependencies
├── Dockerfile               # Docker image
├── docker-compose.yml       # Multi-container setup
├── pytest.ini               # Pytest configuration
└── README.md               # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- Docker & Docker Compose
- PostgreSQL (or MySQL)
- Redis

### Local Development

1. **Clone and setup:**
   ```bash
   cd product_api
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

3. **Database setup:**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

4. **Load sample data (optional):**
   ```bash
   python manage.py shell
   # Use factory_boy to create sample data
   ```

5. **Run server:**
   ```bash
   python manage.py runserver
   ```

6. **Access API:**
   - API: http://localhost:8000/api/
   - Swagger Docs: http://localhost:8000/api/docs/
   - Admin: http://localhost:8000/admin/

### Docker Development

```bash
# Build and start services
docker-compose up --build

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# View logs
docker-compose logs -f web
```

## 🔐 Authentication

### JWT Token Flow

1. **Register user:**
   ```bash
   POST /api/auth/register/
   {
     "username": "john",
     "email": "john@example.com",
     "password": "SecurePass123",
     "password_confirm": "SecurePass123"
   }
   ```

2. **Obtain token:**
   ```bash
   POST /api/auth/token/
   {
     "username": "john",
     "password": "SecurePass123"
   }
   ```

3. **Use token:**
   ```bash
   Authorization: Bearer <your_access_token>
   ```

4. **Refresh token:**
   ```bash
   POST /api/auth/token/refresh/
   {
     "refresh": "<your_refresh_token>"
   }
   ```

## 📚 API Endpoints

### Authentication
- `POST /api/auth/register/` - Register new user
- `POST /api/auth/token/` - Obtain JWT token
- `POST /api/auth/token/refresh/` - Refresh access token

### Accounts
- `GET /api/accounts/users/` - List users (admin only)
- `GET /api/accounts/users/{id}/` - Retrieve user

### Catalog
- `GET /api/catalog/products/` - List products (with filtering/search)
- `POST /api/catalog/products/` - Create product (admin)
- `GET /api/catalog/products/{id}/` - Retrieve product
- `PUT /api/catalog/products/{id}/` - Update product (admin)
- `DELETE /api/catalog/products/{id}/` - Delete product (admin)
- `GET /api/catalog/categories/` - List categories
- `POST /api/catalog/categories/` - Create category (admin)

### Orders
- `GET /api/orders/orders/` - List user orders
- `POST /api/orders/orders/` - Create order
- `GET /api/orders/orders/{id}/` - Retrieve order
- `PUT /api/orders/orders/{id}/` - Update order (admin)

### Monitoring
- `GET /api/health/` - Health check
- `GET /api/metrics/` - Prometheus metrics

## 🔍 Advanced Features

### Filtering & Search

```bash
# Filter by category
GET /api/catalog/products/?category__slug=electronics

# Filter by price range
GET /api/catalog/products/?price=100

# Search products
GET /api/catalog/products/?search=laptop

# Sort by price
GET /api/catalog/products/?ordering=price

# Combined
GET /api/catalog/products/?search=phone&ordering=-price&page=1&page_size=20
```

### Pagination

Default page size: 20, max 100

```bash
GET /api/catalog/products/?page=2&page_size=50
```

### Rate Limiting

- Burst: 60 requests/minute (anonymous)
- Sustained: 1000 requests/day (authenticated)

### Caching

Product list is cached for 2 minutes (120 seconds). Cache invalidated on product changes.

## 🧪 Testing

### Run all tests
```bash
pytest
```

### Run specific test file
```bash
pytest tests/test_accounts.py
```

### Run with coverage
```bash
pytest --cov=src
```

### Test fixtures available
- `api_client` - Unauthenticated client
- `authenticated_client` - Authenticated as regular user
- `admin_client` - Authenticated as admin
- `user` - Factory-created user
- `admin_user` - Factory-created admin user

### Example test
```python
@pytest.mark.django_db
def test_create_product(admin_client):
    category = CategoryFactory()
    data = {
        'name': 'Laptop',
        'category_id': category.id,
        'price': 999.99,
        'inventory_count': 10,
    }
    response = admin_client.post('/api/catalog/products/', data)
    assert response.status_code == 201
```

## 🛠️ Environment Variables

```env
# Django
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (PostgreSQL default)
DATABASE_URL=postgres://user:password@host:5432/dbname

# Redis
REDIS_URL=redis://redis:6379/1

# Static files
DJANGO_STATIC_ROOT=/app/staticfiles

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000

# Optional Sentry error tracking
SENTRY_DSN=
```

## 📦 Database Migrations

### Create migration
```bash
python manage.py makemigrations apps.catalog
```

### Apply migrations
```bash
python manage.py migrate
```

### View migration status
```bash
python manage.py showmigrations
```

### Revert migration
```bash
python manage.py migrate apps.catalog 0001
```

## 🐳 Docker Deployment

### Build images
```bash
docker-compose build
```

### Start services
```bash
docker-compose up -d
```

### Stop services
```bash
docker-compose down
```

### View logs
```bash
docker-compose logs -f web
docker-compose logs -f db
docker-compose logs -f redis
```

### Access shell
```bash
docker-compose exec web python manage.py shell
```

## 🌐 Production Deployment

### Prerequisites
- Ubuntu 20.04+ or similar Linux
- AWS EC2, DigitalOcean, or similar VPS
- Domain name
- SSL certificate (Let's Encrypt)

### 1. Server Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker --version
docker-compose --version
```

### 2. Clone Repository
```bash
cd /opt
sudo git clone <your-repo-url> product_api
cd product_api
```

### 3. Configure Environment
```bash
sudo cp .env.example .env
sudo nano .env
# Set production values:
# - SECRET_KEY (use: openssl rand -base64 32)
# - DEBUG=False
# - ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
# - DATABASE_URL (production database)
# - REDIS_URL (production redis)
```

### 4. Database Setup
```bash
# For PostgreSQL on same server:
docker-compose up -d db
docker-compose exec db createdb -U postgres ecommerce

# Or use managed database service (AWS RDS, DigitalOcean)
```

### 5. Run Application
```bash
sudo docker-compose up -d
sudo docker-compose exec web python manage.py migrate
sudo docker-compose exec web python manage.py createsuperuser
sudo docker-compose exec web python manage.py collectstatic --noinput
```

### 6. Nginx Setup (SSL with Certbot)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Get SSL certificate
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Update nginx config with SSL
sudo nano nginx/nginx.conf

# Add SSL block:
server {
    listen 443 ssl;
    server_name yourdomain.com www.yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # Rest of configuration...
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

### 7. Firewall Configuration
```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 8. Monitoring & Health

- Health check: `GET https://yourdomain.com/api/health/`
- Metrics: `GET https://yourdomain.com/api/metrics/` (Prometheus)
- Logs: `docker-compose logs -f web`

### 9. Backup Strategy

```bash
# PostgreSQL backup (daily cron job)
0 2 * * * docker-compose exec -T db pg_dump -U postgres ecommerce > /backups/db_$(date +\%Y\%m\%d).sql

# Backup to S3 (optional)
# Use aws s3 cp or similar
```

## 🔐 Security Best Practices

1. **Environment Variables**
   - Never commit `.env` files
   - Use strong `SECRET_KEY` (min 32 chars)
   - Use environment-specific settings

2. **Database**
   - Always use HTTPS connections
   - Enable SSL for database connections
   - Use strong passwords
   - Regular backups

3. **Authentication**
   - JWT tokens expire (default 5 mins)
   - Refresh tokens for long-lived sessions
   - Enforce strong password requirements

4. **API Security**
   - Rate limiting enabled by default
   - CORS configured for specific origins
   - CSRF protection enabled
   - XFrame options set to DENY

5. **Deployment**
   - Keep dependencies updated
   - Use read-only filesystem where possible
   - Enable logging and monitoring
   - Use secrets management (AWS Secrets Manager, Vault)
   - Regular security audits

## 📊 Performance Optimization

- **Caching**: Redis caching for product list
- **Database**: Indexes on frequently queried fields
- **Query Optimization**: `select_related()` and `prefetch_related()`
- **Pagination**: Default 20 items per page
- **Compression**: Gzip enabled in Nginx
- **Static Files**: Served from separate location

## 🚨 Troubleshooting

### Port already in use
```bash
# Find and kill process on port 8000
lsof -i :8000
kill -9 <PID>
```

### Database connection error
```bash
# Check database credentials in .env
# Verify database is running: docker-compose ps
# Check logs: docker-compose logs db
```

### Migrations fail
```bash
# Check migration status
python manage.py showmigrations

# Try squashing migrations
python manage.py squashmigrations apps.catalog
```

### Static files not loading
```bash
# Collect static files
python manage.py collectstatic --noinput
# Check STATIC_ROOT in settings
```

## 📝 CI/CD Pipeline

GitHub Actions workflow runs on every push:
1. Lint with Flake8
2. Run test suite
3. Check coverage
4. (Optional) Deploy to production

View workflow: `.github/workflows/ci.yml`

## 📚 Additional Resources

- [Django REST Framework Docs](https://www.django-rest-framework.org/)
- [Simple JWT Docs](https://django-rest-framework-simplejwt.readthedocs.io/)
- [drf-spectacular Docs](https://drf-spectacular.readthedocs.io/)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)
- [Docker Docs](https://docs.docker.com/)

## 📄 License

This project is provided as-is for production use.

## 👥 Support

For issues and questions, open a GitHub issue or contact the development team.

---

**Version**: 1.0.0
**Last Updated**: May 2026


Quick start

cd /home/bhushan/production_project/product_api

# Option 1: Automated setup (recommended)
chmod +x scripts/quickstart.sh
./scripts/quickstart.sh

# Option 2: Manual setup
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver


