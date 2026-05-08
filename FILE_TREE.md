# Project File Tree - E-Commerce API

## Complete Directory Structure

```
product_api/
│
├── 📄 manage.py                              # Django management CLI
├── 📄 requirements.txt                       # Python dependencies
├── 📄 package.json                           # Node.js metadata (optional)
├── 📄 pytest.ini                             # Pytest configuration
├── 📄 .flake8                                # Flake8 linting config
├── 📄 .gitignore                             # Git ignore patterns
├── 📄 .dockerignore                          # Docker build ignore
├── 📄 .env.example                           # Environment template
│
├── 📚 DOCUMENTATION
│   ├── 📄 README.md                          # Main project guide
│   ├── 📄 PROJECT_SUMMARY.md                 # Quick reference
│   ├── 📄 ARCHITECTURE.md                    # Design patterns & structure
│   ├── 📄 DEPLOYMENT.md                      # Production deployment guide
│   ├── 📄 SECURITY.md                        # Security best practices
│   └── 📄 TESTING.md                         # Testing guide
│
├── 🐳 DOCKER & INFRASTRUCTURE
│   ├── 📄 Dockerfile                         # Docker image definition
│   ├── 📄 docker-compose.yml                 # Multi-container setup
│   │
│   ├── 📂 nginx/
│   │   └── 📄 nginx.conf                     # Nginx web server config
│   │
│   ├── 📂 certbot/                           # SSL certificates (generated)
│   │   └── 📂 conf/
│   │
│   └── 📂 staticfiles/                       # Static files (generated)
│
├── ⚙️ CI/CD PIPELINE
│   └── 📂 .github/
│       └── 📂 workflows/
│           └── 📄 ci.yml                     # GitHub Actions pipeline
│
├── 🔧 SCRIPTS
│   └── 📂 scripts/
│       ├── 📄 quickstart.sh                  # One-command setup
│       ├── 📄 seed_data.py                   # Sample data generator
│       ├── 📄 backup-db.sh                   # Database backup script
│       └── 📄 renew-ssl.sh                   # SSL renewal script
│
├── 💾 APPLICATION LAYER (src/)
│   │
│   ├── 📂 config/                            # Django configuration
│   │   ├── 📄 __init__.py
│   │   ├── 📄 settings.py                    # Main configuration
│   │   │                                     # - Database setup
│   │   │                                     # - Cache configuration
│   │   │                                     # - Logging setup
│   │   │                                     # - REST Framework config
│   │   │                                     # - JWT settings
│   │   │                                     # - Rate limiting
│   │   │                                     # - CORS config
│   │   │
│   │   ├── 📄 urls.py                        # URL routing
│   │   │   ├── /api/auth/              # Authentication endpoints
│   │   │   ├── /api/accounts/          # User management
│   │   │   ├── /api/catalog/           # Products & categories
│   │   │   ├── /api/orders/            # Order management
│   │   │   ├── /api/health/            # Health check
│   │   │   ├── /api/metrics/           # Monitoring metrics
│   │   │   ├── /api/docs/              # API documentation
│   │   │   └── /admin/                 # Django admin
│   │   │
│   │   ├── 📄 wsgi.py                       # WSGI application
│   │   └── 📄 asgi.py                       # ASGI application
│   │
│   ├── 📂 core/                             # Shared infrastructure
│   │   ├── 📄 __init__.py
│   │   │
│   │   ├── 📄 exceptions.py                 # Custom exception handler
│   │   │   └── Returns formatted error responses
│   │   │
│   │   ├── 📄 middleware.py                 # Request logging
│   │   │   └── Logs all HTTP requests with duration
│   │   │
│   │   ├── 📄 pagination.py                 # Pagination config
│   │   │   └── StandardResultsSetPagination
│   │   │       - 20 items/page (default)
│   │   │       - Max 100 items/page
│   │   │
│   │   ├── 📄 throttling.py                 # Rate limiting
│   │   │   ├── BurstRateThrottle (60/hour)
│   │   │   └── SustainedRateThrottle (1000/day)
│   │   │
│   │   ├── 📄 permissions.py                # Custom permissions
│   │   │   ├── IsAdminOrReadOnly
│   │   │   └── IsOwnerOrReadOnly
│   │   │
│   │   ├── 📄 health.py                     # Health check endpoint
│   │   │   └── GET /api/health/ → {status: ok}
│   │   │
│   │   └── 📄 monitoring.py                 # Prometheus metrics
│   │       └── GET /api/metrics/ → Prometheus format
│   │
│   └── 📂 apps/                             # Business applications
│       ├── 📄 __init__.py
│       │
│       ├── 📂 accounts/                     # User management
│       │   ├── 📄 __init__.py
│       │   ├── 📄 apps.py                   # App config
│       │   │
│       │   ├── 📄 models.py                 # User model
│       │   │   └── User extends AbstractUser
│       │   │       - username (unique)
│       │   │       - email (unique)
│       │   │       - first_name, last_name
│       │   │       - is_staff, is_active
│       │   │
│       │   ├── 📄 serializers.py            # Serializers
│       │   │   ├── UserSerializer
│       │   │   └── RegisterSerializer
│       │   │       - Validates password match
│       │   │       - Enforces password requirements
│       │   │       - Hashes password on save
│       │   │
│       │   ├── 📄 views.py                  # Views
│       │   │   ├── UserRegistrationView
│       │   │   │   POST /api/auth/register/
│       │   │   │   - Public endpoint
│       │   │   │   - Creates new user
│       │   │   │   - Validates password strength
│       │   │   │
│       │   │   └── UserViewSet
│       │   │       GET /api/accounts/users/
│       │   │       - Admin only
│       │   │       - List all users with pagination
│       │   │
│       │   ├── 📄 urls.py                   # URL patterns
│       │   ├── 📄 admin.py                  # Django admin config
│       │   ├── 📄 tests.py                  # Placeholder
│       │   │
│       │   └── 📂 migrations/               # Database migrations
│       │       └── 📄 __init__.py
│       │
│       ├── 📂 catalog/                      # Products & categories
│       │   ├── 📄 __init__.py
│       │   ├── 📄 apps.py
│       │   │
│       │   ├── 📄 models.py                 # Models
│       │   │   │
│       │   │   ├── Category
│       │   │   │   - name (unique)
│       │   │   │   - slug (auto-generated)
│       │   │   │   - description
│       │   │   │   - Relation: has many Products
│       │   │   │
│       │   │   └── Product
│       │   │       - category (FK)
│       │   │       - name
│       │   │       - slug (unique, auto-generated)
│       │   │       - description
│       │   │       - price (Decimal)
│       │   │       - inventory_count
│       │   │       - active (Boolean)
│       │   │       - created_at, updated_at
│       │   │       - Indexes on slug, name
│       │   │
│       │   ├── 📄 serializers.py
│       │   │   ├── CategorySerializer
│       │   │   │   - Read-only slug
│       │   │   │
│       │   │   └── ProductSerializer
│       │   │       - Nested category
│       │   │       - Validates price > 0
│       │   │       - Validates inventory >= 0
│       │   │       - Read-only calculated fields
│       │   │
│       │   ├── 📄 views.py
│       │   │   │
│       │   │   ├── ProductViewSet
│       │   │   │   GET /api/catalog/products/ (cached 2 min)
│       │   │   │   POST /api/catalog/products/ (admin only)
│       │   │   │   - Filtering by category, price, active
│       │   │   │   - Search by name, description
│       │   │   │   - Ordering by price, created_at
│       │   │   │   - Pagination: 20/page (max 100)
│       │   │   │   - Rate limiting enabled
│       │   │   │
│       │   │   └── CategoryViewSet
│       │   │       GET /api/catalog/categories/
│       │   │       - Lookup by slug
│       │   │
│       │   ├── 📄 urls.py
│       │   ├── 📄 admin.py
│       │   ├── 📄 tests.py
│       │   │
│       │   └── 📂 migrations/
│       │       └── 📄 __init__.py
│       │
│       └── 📂 orders/                       # Order management
│           ├── 📄 __init__.py
│           ├── 📄 apps.py
│           │
│           ├── 📄 models.py                 # Models
│           │   │
│           │   ├── Order
│           │   │   - user (FK to User)
│           │   │   - reference (unique)
│           │   │   - status (pending/processing/completed/cancelled)
│           │   │   - total_amount (calculated)
│           │   │   - created_at, updated_at
│           │   │   - Relation: has many OrderItems
│           │   │
│           │   └── OrderItem
│           │       - order (FK)
│           │       - product (FK, protected)
│           │       - quantity
│           │       - unit_price (snapshot of price)
│           │
│           ├── 📄 serializers.py
│           │   ├── OrderItemSerializer
│           │   │   - Validates quantity >= 1
│           │   │
│           │   └── OrderSerializer
│           │       - Nested items
│           │       - Transactional create()
│           │       - Auto-generates reference
│           │       - Calculates total_amount
│           │
│           ├── 📄 views.py
│           │   └── OrderViewSet
│           │       POST /api/orders/orders/ (auth required)
│           │       GET /api/orders/orders/ (own orders only)
│           │       - Admins see all orders
│           │       - Query optimization with select_related
│           │       - Transactional order creation
│           │
│           ├── 📄 urls.py
│           ├── 📄 admin.py
│           ├── 📄 tests.py
│           │
│           └── 📂 migrations/
│               └── 📄 __init__.py
│
├── 🧪 TESTING (tests/)
│   ├── 📄 __init__.py
│   │
│   ├── 📄 conftest.py                       # Pytest configuration
│   │   ├── Fixtures:
│   │   │   - api_client (unauthenticated)
│   │   │   - authenticated_client (user)
│   │   │   - admin_client (admin)
│   │   │   - user (factory)
│   │   │   - admin_user (factory)
│   │   │
│   │   └── Pytest markers and configuration
│   │
│   ├── 📄 factories.py                      # Factory Boy factories
│   │   ├── UserFactory
│   │   ├── AdminUserFactory
│   │   ├── CategoryFactory
│   │   ├── ProductFactory
│   │   ├── OrderFactory
│   │   └── OrderItemFactory
│   │
│   ├── 📄 test_accounts.py                  # Account tests
│   │   ├── test_user_registration
│   │   ├── test_registration_validation
│   │   ├── test_password_strength
│   │   └── test_user_list_admin_only
│   │
│   ├── 📄 test_catalog.py                   # Catalog tests
│   │   ├── test_list_products
│   │   ├── test_filter_products_by_category
│   │   ├── test_search_products
│   │   ├── test_product_validation
│   │   └── test_list_categories
│   │
│   ├── 📄 test_orders.py                    # Order tests
│   │   ├── test_create_order
│   │   ├── test_list_user_orders
│   │   ├── test_order_filtering
│   │   ├── test_order_unauthenticated
│   │   └── test_admin_view_all_orders
│   │
│   └── 📄 test_core.py                      # Core tests
│       ├── test_health_check
│       └── test_metrics_endpoint
│
└── 📊 AUTO-GENERATED DIRECTORIES (after setup)
    ├── 📂 venv/                             # Python virtual environment
    │   ├── 📂 bin/
    │   ├── 📂 lib/
    │   └── 📂 include/
    │
    └── 📂 __pycache__/                      # Python cache
        └── (compiled .pyc files)

```

## File Statistics

| Category | Count | Type |
|----------|-------|------|
| Python Files | 40+ | .py |
| Config Files | 8 | .yml, .ini, .conf, .json |
| Documentation | 6 | .md |
| Docker Files | 2 | Dockerfile, docker-compose.yml |
| CI/CD | 1 | GitHub Actions workflow |
| Scripts | 3 | .sh, .py |
| **Total** | **70+** | **files** |

## Key Directory Purposes

### `/src/config/`
- **Purpose**: Django project configuration
- **Files**: settings.py (main), urls.py (routing), wsgi.py, asgi.py
- **Key**: Centralized configuration for all apps

### `/src/core/`
- **Purpose**: Shared infrastructure and utilities
- **Files**: exceptions, middleware, permissions, pagination, throttling, health, monitoring
- **Key**: Reusable components across all apps

### `/src/apps/accounts/`
- **Purpose**: User authentication and management
- **Models**: User (extends AbstractUser)
- **Endpoints**: /api/auth/register/, /api/accounts/users/
- **Key**: Role-based access control

### `/src/apps/catalog/`
- **Purpose**: Product and category management
- **Models**: Category, Product
- **Endpoints**: /api/catalog/products/, /api/catalog/categories/
- **Key**: Search, filter, pagination, caching

### `/src/apps/orders/`
- **Purpose**: Order management
- **Models**: Order, OrderItem
- **Endpoints**: /api/orders/orders/
- **Key**: Transactional order creation

### `/tests/`
- **Purpose**: Test suite
- **Key Files**: conftest.py (fixtures), factories.py (test data)
- **Test Coverage**: 4 main test modules + core tests

### `/nginx/`
- **Purpose**: Web server configuration
- **Key**: SSL setup, rate limiting, static file serving, security headers

### `/scripts/`
- **Purpose**: Utility scripts
- **Key Files**: quickstart.sh, seed_data.py, backup scripts

## File Count by Type

```
Python (.py)               : 45 files
Configuration (.yml)       : 2 files
Configuration (.ini, .json): 4 files
Markdown (.md)            : 7 files
Shell scripts (.sh)       : 2 files
Nginx config (.conf)      : 1 file
Other (.txt, .example)    : 2 files
─────────────────────────────────
TOTAL                     : 63+ files
```

## Lines of Code (Approximate)

```
Configuration     : 800 lines (settings, docker-compose, nginx)
Core Utilities    : 400 lines (middleware, permissions, etc.)
Models            : 300 lines (User, Category, Product, Order)
Serializers       : 400 lines (validation, nested serializers)
Views/Viewsets    : 350 lines (CRUD, filtering, permissions)
Tests             : 350 lines (40+ test cases)
Documentation     : 2000+ lines (guides, best practices)
Scripts           : 200 lines (seed data, deployment)
─────────────────────────────────
TOTAL             : 5,000+ lines
```

## Quick Reference: Finding Files

| What | Where |
|------|-------|
| Django Settings | `src/config/settings.py` |
| URL Routing | `src/config/urls.py` |
| Database Models | `src/apps/{app}/models.py` |
| API Endpoints | `src/apps/{app}/views.py` |
| Input Validation | `src/apps/{app}/serializers.py` |
| Permissions | `src/core/permissions.py` |
| Tests | `tests/test_*.py` |
| Test Fixtures | `tests/conftest.py` |
| Docker Setup | `docker-compose.yml` |
| Web Server | `nginx/nginx.conf` |
| CI/CD | `.github/workflows/ci.yml` |
| Environment | `.env.example` |
| Dependencies | `requirements.txt` |

---

**Last Updated**: May 2026
