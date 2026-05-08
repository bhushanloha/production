# Testing Guide - E-Commerce API

## Overview

Comprehensive testing guide for the E-commerce API, covering unit tests, integration tests, and best practices.

## Table of Contents

1. [Test Structure](#test-structure)
2. [Running Tests](#running-tests)
3. [Writing Tests](#writing-tests)
4. [Test Coverage](#test-coverage)
5. [Mocking & Fixtures](#mocking--fixtures)
6. [Integration Tests](#integration-tests)
7. [Performance Testing](#performance-testing)

## Test Structure

```
tests/
├── __init__.py              # Test package
├── conftest.py              # Pytest configuration & fixtures
├── factories.py             # Factory Boy model factories
├── test_accounts.py         # Account app tests
├── test_catalog.py          # Catalog app tests
├── test_orders.py           # Order app tests
└── test_core.py             # Core utilities tests
```

## Running Tests

### Basic Commands

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_accounts.py

# Run specific test class
pytest tests/test_catalog.py::TestCatalog

# Run specific test
pytest tests/test_catalog.py::TestCatalog::test_list_products

# Verbose output
pytest -v

# Show print statements
pytest -s

# Stop at first failure
pytest -x

# Run last failed tests
pytest --lf

# Run failed tests first, then others
pytest --ff
```

### With Coverage

```bash
# Run tests with coverage
pytest --cov=src --cov-report=html

# View coverage report
open htmlcov/index.html

# Coverage target: 80%+ for production code
```

### With Markers

```bash
# Run only fast tests
pytest -m "not slow"

# Run slow tests
pytest -m slow

# Run database tests
pytest -m django_db
```

### Docker Testing

```bash
# Run tests in Docker
docker-compose exec web pytest

# Run with coverage
docker-compose exec web pytest --cov=src

# Run specific test
docker-compose exec web pytest tests/test_accounts.py
```

## Writing Tests

### Test Structure Pattern

```python
import pytest
from rest_framework import status

@pytest.mark.django_db  # Mark tests that need database
class TestProductCRUD:
    """Test product CRUD operations"""

    def test_create_product(self, admin_client):
        """Test creating a product"""
        data = {
            'name': 'Test Product',
            'price': 99.99,
            'inventory_count': 10,
            'category_id': 1,
        }
        response = admin_client.post('/api/catalog/products/', data)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['name'] == 'Test Product'

    def test_retrieve_product(self, api_client, product):
        """Test retrieving a product"""
        response = api_client.get(f'/api/catalog/products/{product.id}/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['id'] == product.id

    def test_update_product(self, admin_client, product):
        """Test updating a product"""
        data = {'name': 'Updated Product', 'price': 49.99}
        response = admin_client.patch(f'/api/catalog/products/{product.id}/', data)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'Updated Product'

    def test_delete_product(self, admin_client, product):
        """Test deleting a product"""
        response = admin_client.delete(f'/api/catalog/products/{product.id}/')
        assert response.status_code == status.HTTP_204_NO_CONTENT
```

### Naming Conventions

```python
# Good test names
def test_user_can_register_with_valid_data():
def test_user_cannot_register_with_duplicate_email():
def test_product_price_validation_rejects_negative():
def test_admin_can_delete_product():

# Bad test names
def test_1():
def test_user():
def test_something():
```

### Test Docstrings

```python
def test_create_order(authenticated_client):
    """
    Test creating an order with valid items.
    
    Verifies:
    - Order is created successfully
    - Total amount is calculated correctly
    - Order reference is unique
    - User is assigned correctly
    """
```

## Test Coverage

### Measuring Coverage

```bash
# Generate coverage report
pytest --cov=src --cov-report=term-missing

# HTML report
pytest --cov=src --cov-report=html
# View: htmlcov/index.html

# Coverage requirements
# - Critical paths: 100%
# - Main logic: 80%+
# - Utils: 60%+
```

### Coverage Goals by Component

| Component | Target | Priority |
|-----------|--------|----------|
| Serializers | 90% | High |
| Views | 85% | High |
| Models | 80% | High |
| Permissions | 100% | High |
| Utils | 70% | Medium |
| Admin | 50% | Low |

## Mocking & Fixtures

### Common Fixtures

```python
# conftest.py

@pytest.fixture
def api_client():
    """Unauthenticated API client"""
    return APIClient()

@pytest.fixture
def authenticated_client(user):
    """Authenticated client as regular user"""
    client = APIClient()
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return client

@pytest.fixture
def admin_client(admin_user):
    """Authenticated client as admin"""
    client = APIClient()
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(admin_user)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return client
```

### Factory Usage

```python
from tests.factories import UserFactory, ProductFactory

@pytest.mark.django_db
def test_product_query():
    # Create 5 products
    products = ProductFactory.create_batch(5)
    assert len(products) == 5
    
    # Create with specific attributes
    product = ProductFactory(name='Laptop', price=999.99)
    assert product.name == 'Laptop'

@pytest.mark.django_db
def test_user_creation():
    user = UserFactory(username='john', email='john@example.com')
    assert user.username == 'john'
```

### Mocking External Services

```python
from unittest import mock
import pytest

@pytest.mark.django_db
def test_send_order_confirmation_email(order):
    """Test sending order confirmation"""
    with mock.patch('apps.orders.tasks.send_email.delay') as mock_send:
        # Trigger email
        order.send_confirmation()
        
        # Assert it was called
        mock_send.assert_called_once()
        args, kwargs = mock_send.call_args
        assert order.id in args
```

## Integration Tests

### API Integration Test Example

```python
@pytest.mark.django_db
class TestOrderIntegration:
    """Integration tests for complete order flow"""

    def test_complete_order_flow(self, authenticated_client, user):
        """
        Test complete order flow:
        1. Register user
        2. Browse products
        3. Create order
        4. Retrieve order
        """
        # Create products
        product1 = ProductFactory(price=100, inventory_count=10)
        product2 = ProductFactory(price=50, inventory_count=5)
        
        # Create order
        order_data = {
            'items': [
                {'product_id': product1.id, 'quantity': 1},
                {'product_id': product2.id, 'quantity': 2},
            ]
        }
        response = authenticated_client.post('/api/orders/orders/', order_data, format='json')
        assert response.status_code == 201
        order_id = response.data['id']
        
        # Verify order
        response = authenticated_client.get(f'/api/orders/orders/{order_id}/')
        assert response.status_code == 200
        assert response.data['total_amount'] == '200.00'  # 100 + (50*2)
        
        # Verify items
        assert len(response.data['items']) == 2
```

## Performance Testing

### Load Testing with Locust

```python
# locustfile.py
from locust import HttpUser, task, between

class ProductAPIUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def list_products(self):
        self.client.get("/api/catalog/products/")

    @task(1)
    def search_products(self):
        self.client.get("/api/catalog/products/?search=laptop")

    @task
    def view_product(self):
        self.client.get(f"/api/catalog/products/{1}/")

# Run
# locust -f locustfile.py --host=http://localhost:8000
```

### Query Performance Test

```python
@pytest.mark.django_db
def test_product_list_query_efficiency(django_assert_num_queries):
    """Test that product list doesn't cause N+1 queries"""
    ProductFactory.create_batch(10)
    
    # Should only query database twice:
    # 1. Get products
    # 2. Get pagination metadata
    with django_assert_num_queries(2):
        api_client.get('/api/catalog/products/')
```

### Cache Efficiency Test

```python
@pytest.mark.django_db
def test_product_list_cache_hit(api_client, settings):
    """Test that product list is properly cached"""
    ProductFactory.create_batch(5)
    
    # First request (cache miss)
    response1 = api_client.get('/api/catalog/products/')
    assert response1.status_code == 200
    
    # Second request (cache hit)
    response2 = api_client.get('/api/catalog/products/')
    assert response2.status_code == 200
    assert response1.data == response2.data
```

## Test Best Practices

### Do's ✅

```python
# ✅ Use descriptive names
def test_user_cannot_create_order_without_authentication():
    pass

# ✅ Organize related tests in classes
@pytest.mark.django_db
class TestUserRegistration:
    def test_successful_registration(self):
        pass
    def test_duplicate_email_rejected(self):
        pass

# ✅ Use fixtures for setup
def test_product_update(product):  # product is auto-created by factory
    pass

# ✅ Test one thing per test
def test_price_validation():
    # Only test price validation, not inventory too
    pass

# ✅ Use parametrize for similar tests
@pytest.mark.parametrize("price,should_fail", [
    (-10, True),
    (0, True),
    (10, False),
    (999999.99, False),
])
def test_price_validation(price, should_fail):
    pass
```

### Don'ts ❌

```python
# ❌ Multiple assertions testing different things
def test_order():
    # Creates order, checks email, verifies cache, etc. (too much!)
    order = create_order()
    assert order.id
    assert send_email_called()
    assert cache_populated()

# ❌ Test interdependencies
def test_first():
    order = create_order()
    # Next test depends on this order being created

# ❌ Flaky tests (time-dependent)
def test_order_timestamp():
    order = Order.objects.create()
    assert order.created_at == datetime.now()  # Can fail due to timing!

# ❌ Slow tests without marking
@pytest.mark.slow  # Mark slow tests
def test_heavy_computation():
    pass
```

## Continuous Integration

### GitHub Actions

```yaml
# .github/workflows/ci.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      
      - name: Install dependencies
        run: pip install -r requirements.txt
      
      - name: Run tests
        run: pytest --cov=src
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

## Test Utilities

### Custom Assertions

```python
def assert_list_response(response, count=None):
    """Helper to assert paginated list responses"""
    assert response.status_code == 200
    assert 'count' in response.data
    assert 'results' in response.data
    if count is not None:
        assert len(response.data['results']) == count

# Usage
assert_list_response(response, count=20)
```

---

**Last Updated**: May 2026
