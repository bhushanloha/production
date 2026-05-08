# Architecture Documentation - E-Commerce API

## Overview

This document explains the clean architecture design of the E-commerce API, including design patterns, layer separation, and best practices.

## Table of Contents

1. [Architecture Layers](#architecture-layers)
2. [Design Patterns](#design-patterns)
3. [Folder Structure](#folder-structure)
4. [Data Flow](#data-flow)
5. [Dependency Injection](#dependency-injection)
6. [Error Handling](#error-handling)
7. [Scalability Patterns](#scalability-patterns)

## Architecture Layers

The application follows **Clean Architecture** principles with clear separation of concerns:

```
┌─────────────────────────────────────────────┐
│         Presentation Layer (HTTP)           │
│       (REST API, Serializers)               │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│         Application Layer                   │
│  (Views, ViewSets, Routing)                 │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│         Business Logic Layer                │
│  (Models, Services, Validators)             │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│         Data Access Layer (ORM)             │
│  (Django ORM, Database)                     │
└─────────────────────────────────────────────┘
```

### 1. Presentation Layer (HTTP/REST)

**Location**: `serializers.py` files

**Responsibility**:
- Request validation
- Response serialization
- Data transformation for API consumers

**Example**:
```python
# apps/catalog/serializers.py
class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    
    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be positive")
        return value
```

### 2. Application Layer (HTTP Handler)

**Location**: `views.py`, `urls.py`

**Responsibility**:
- Handle HTTP requests/responses
- Route requests
- Apply permissions and authentication
- Delegate to business logic

**Example**:
```python
# apps/catalog/views.py
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('category')
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    
    def perform_create(self, serializer):
        # Application logic
        serializer.save()
```

### 3. Business Logic Layer (Domain)

**Location**: `models.py`, `services/` (optional)

**Responsibility**:
- Core business rules
- Data validation
- Business operations
- Domain models

**Example**:
```python
# apps/orders/models.py
class Order(models.Model):
    STATUS_CHOICES = [('pending', 'Pending'), ('completed', 'Completed')]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES)
    
    def can_cancel(self):
        """Business rule: only pending orders can be cancelled"""
        return self.status == 'pending'
```

### 4. Data Access Layer (Persistence)

**Location**: Django ORM, Database

**Responsibility**:
- Database queries
- Data persistence
- Query optimization
- Transactions

**Example**:
```python
# Efficient query with select_related
orders = Order.objects.select_related('user').prefetch_related('items__product')

# Database operations
with transaction.atomic():
    order = Order.objects.create(user=user, reference=ref)
    OrderItem.objects.bulk_create(order_items)
```

## Design Patterns

### 1. Repository Pattern (Implicit with ORM)

```python
# Data access abstraction
class ProductRepository:
    @staticmethod
    def get_active_products():
        return Product.objects.filter(active=True)
    
    @staticmethod
    def get_by_category(category_id):
        return Product.objects.filter(category_id=category_id, active=True)
```

### 2. Factory Pattern

```python
# tests/factories.py - Factory Boy for test data
class ProductFactory(factory.django.DjangoModelFactory):
    name = factory.Faker('word')
    price = factory.Faker('pydecimal', left_digits=5, right_digits=2)
    category = factory.SubFactory(CategoryFactory)
```

### 3. Decorator Pattern

```python
# Permission decorators
from rest_framework.decorators import permission_classes, api_view

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_view(request):
    pass
```

### 4. Strategy Pattern (for Throttling)

```python
# core/throttling.py
class BurstRateThrottle(AnonRateThrottle):
    scope = 'burst'
    rate = '60/hour'

class SustainedRateThrottle(UserRateThrottle):
    scope = 'sustained'
    rate = '1000/day'
```

### 5. Observer Pattern (Signals)

```python
# Optional: Django signals for side effects
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=Order)
def order_created(sender, instance, created, **kwargs):
    if created:
        send_order_confirmation_email(instance)
```

## Folder Structure

### Complete Project Structure

```
product_api/
│
├── 📄 manage.py                    # Django management command
├── 📄 requirements.txt             # Python dependencies
├── 📄 Dockerfile                   # Docker image definition
├── 📄 docker-compose.yml           # Multi-container orchestration
├── 📄 pytest.ini                   # Pytest configuration
├── 📄 .flake8                      # Linting rules
├── 📄 .env.example                 # Environment template
├── 📄 .gitignore                   # Git ignore rules
├── 📄 README.md                    # Main documentation
├── 📄 DEPLOYMENT.md                # Deployment guide
├── 📄 SECURITY.md                  # Security guide
├── 📄 TESTING.md                   # Testing guide
├── 📄 ARCHITECTURE.md              # This file
│
├── 📂 src/                         # Application source
│   │
│   ├── 📂 config/                  # Django configuration
│   │   ├── 📄 __init__.py
│   │   ├── 📄 settings.py          # Main settings (DB, cache, logging)
│   │   ├── 📄 urls.py              # URL routing
│   │   ├── 📄 asgi.py              # ASGI application
│   │   └── 📄 wsgi.py              # WSGI application
│   │
│   ├── 📂 core/                    # Shared infrastructure
│   │   ├── 📄 __init__.py
│   │   ├── 📄 exceptions.py        # Custom exception handler
│   │   ├── 📄 middleware.py        # Request logging middleware
│   │   ├── 📄 pagination.py        # Pagination configuration
│   │   ├── 📄 throttling.py        # Rate limiting rules
│   │   ├── 📄 permissions.py       # Custom permission classes
│   │   ├── 📄 health.py            # Health check endpoint
│   │   └── 📄 monitoring.py        # Prometheus metrics
│   │
│   └── 📂 apps/                    # Business applications
│       │
│       ├── 📂 accounts/            # User management
│       │   ├── 📄 __init__.py
│       │   ├── 📄 apps.py          # App configuration
│       │   ├── 📄 models.py        # User model
│       │   ├── 📄 serializers.py   # User serializers
│       │   ├── 📄 views.py         # User viewsets
│       │   ├── 📄 urls.py          # URL patterns
│       │   ├── 📄 admin.py         # Admin configuration
│       │   ├── 📄 tests.py         # Tests
│       │   └── 📂 migrations/
│       │       └── 📄 __init__.py
│       │
│       ├── 📂 catalog/             # Products & categories
│       │   ├── 📄 __init__.py
│       │   ├── 📄 apps.py
│       │   ├── 📄 models.py        # Category, Product models
│       │   ├── 📄 serializers.py   # Product serializers
│       │   ├── 📄 views.py         # Product viewsets
│       │   ├── 📄 urls.py
│       │   ├── 📄 admin.py
│       │   ├── 📄 tests.py
│       │   └── 📂 migrations/
│       │       └── 📄 __init__.py
│       │
│       └── 📂 orders/              # Order management
│           ├── 📄 __init__.py
│           ├── 📄 apps.py
│           ├── 📄 models.py        # Order, OrderItem models
│           ├── 📄 serializers.py   # Order serializers
│           ├── 📄 views.py         # Order viewsets
│           ├── 📄 urls.py
│           ├── 📄 admin.py
│           ├── 📄 tests.py
│           └── 📂 migrations/
│               └── 📄 __init__.py
│
├── 📂 tests/                       # Test suite
│   ├── 📄 __init__.py
│   ├── 📄 conftest.py              # Pytest fixtures
│   ├── 📄 factories.py             # Factory Boy factories
│   ├── 📄 test_accounts.py         # Account tests
│   ├── 📄 test_catalog.py          # Catalog tests
│   ├── 📄 test_orders.py           # Order tests
│   └── 📄 test_core.py             # Core tests
│
├── 📂 nginx/                       # Nginx configuration
│   └── 📄 nginx.conf               # Web server config
│
├── 📂 scripts/                     # Utility scripts
│   ├── 📄 quickstart.sh            # Quick start script
│   └── 📄 seed_data.py             # Sample data loader
│
├── 📂 .github/
│   └── 📂 workflows/
│       └── 📄 ci.yml               # GitHub Actions CI
│
└── 📂 staticfiles/                 # Static files (generated)
    └── (admin, CSS, JS)
```

## Data Flow

### Request Flow (API Call)

```
1. HTTP Request
   ↓
2. Nginx (Reverse Proxy)
   ↓
3. Django Middleware
   - CORS
   - Auth
   - Request Logging
   ↓
4. URL Router (urls.py)
   ↓
5. View/ViewSet
   - Check Permissions
   - Throttle Check
   ↓
6. Serializer
   - Validate Input
   - Call Model/Business Logic
   ↓
7. Model (Business Logic)
   - Execute Domain Logic
   - Save to Database
   ↓
8. ORM → Database
   ↓
9. Response Serialization
   ↓
10. Middleware (Response Processing)
    ↓
11. HTTP Response
```

### Example: Create Product

```python
# 1. Client sends: POST /api/catalog/products/
POST_DATA = {
    "name": "Laptop",
    "price": 999.99,
    "category_id": 1
}

# 2. Django routes to ProductViewSet.create()
# 3. View calls ProductSerializer.is_valid()
# 4. Serializer validates data
# 5. Serializer calls serializer.save()
# 6. Model.save() is called
# 7. Product record created in database
# 8. Response serialized and returned

# 9. Client receives 201 Created
{
    "id": 1,
    "name": "Laptop",
    "price": "999.99",
    "category": {
        "id": 1,
        "name": "Electronics"
    }
}
```

## Dependency Injection

### Method-level DI (View Context)

```python
class OrderViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        # Implicit DI: request comes from self.request
        return Order.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        # Implicit DI: user comes from authenticated request
        serializer.save(user=self.request.user)
```

### Factory-based DI (Testing)

```python
# tests/conftest.py
@pytest.fixture
def authenticated_client(user):
    # DI: inject authenticated client
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return client
```

## Error Handling

### Exception Hierarchy

```
APIException (DRF)
├── ValidationError          # 400 - Input validation failed
├── AuthenticationFailed     # 401 - Authentication required
├── PermissionDenied         # 403 - Permission required
├── NotFound                 # 404 - Resource not found
├── ParseError               # 400 - Request parsing error
└── ThrottledError           # 429 - Rate limit exceeded

Custom
├── BusinessLogicError       # 400 - Business rule violation
└── CustomError              # 5xx - Application error
```

### Custom Exception Handler

```python
# core/exceptions.py
def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        response.data = {
            'status_code': response.status_code,
            'errors': response.data,
        }
    return response
```

### Usage Example

```python
def validate_price(self, value):
    if value <= 0:
        raise serializers.ValidationError("Price must be positive")
    return value
```

## Scalability Patterns

### 1. Database Query Optimization

```python
# ✅ Good - Avoid N+1 queries
orders = Order.objects.select_related('user').prefetch_related('items__product')

# ❌ Bad - N+1 query problem
for order in Order.objects.all():
    print(order.user.name)  # Queries database in loop!
```

### 2. Caching Strategy

```python
from django.views.decorators.cache import cache_page

@method_decorator(cache_page(120), name='list')
class ProductViewSet(viewsets.ModelViewSet):
    # Product list cached for 2 minutes
    pass
```

### 3. Pagination

```python
# Limit data returned per request
class StandardResultsSetPagination(PageNumberPagination):
    page_size = 20
    max_page_size = 100
```

### 4. Async Support (Optional)

```python
# For CPU-bound or I/O-bound tasks
from celery import shared_task

@shared_task
def send_order_email(order_id):
    order = Order.objects.get(id=order_id)
    send_email(order.user.email)
```

### 5. Read Replicas (Production)

```python
# For high-read workloads
databases = {
    'default': {...},        # Write database
    'replica': {...},        # Read-only replica
}

# Read queries
Product.objects.using('replica').all()

# Write queries (default)
Product.objects.create(...)
```

## Testing Architecture

### Unit Tests

```python
# Test individual components in isolation
@pytest.mark.django_db
def test_product_price_validation():
    with pytest.raises(ValidationError):
        Product(price=-10).full_clean()
```

### Integration Tests

```python
# Test multiple components working together
@pytest.mark.django_db
def test_create_order_flow(authenticated_client):
    response = authenticated_client.post('/api/orders/orders/', {...})
    assert response.status_code == 201
```

### End-to-End Tests

```python
# Test complete user workflows
def test_user_can_purchase_product_flow():
    # Register → Login → Browse → Order → Confirm
    pass
```

---

**Last Updated**: May 2026

## Key Principles

1. **Separation of Concerns**: Each layer has a specific responsibility
2. **DRY (Don't Repeat Yourself)**: Shared code in `core/`
3. **SOLID Principles**: Single responsibility, Open/closed, Liskov substitution, Interface segregation, Dependency inversion
4. **Testability**: Code structure enables easy testing
5. **Maintainability**: Clear folder structure and naming conventions
6. **Scalability**: Optimized queries, caching, and async support
