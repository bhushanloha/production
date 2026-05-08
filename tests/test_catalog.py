import pytest
from tests.factories import CategoryFactory, ProductFactory


@pytest.mark.django_db
class TestCatalog:
    def test_list_products(self, api_client):
        ProductFactory.create_batch(5)
        response = api_client.get('/api/catalog/products/')
        assert response.status_code == 200
        assert len(response.data['results']) == 5

    def test_filter_products_by_category(self, api_client):
        category1 = CategoryFactory()
        category2 = CategoryFactory()
        ProductFactory.create_batch(3, category=category1)
        ProductFactory.create_batch(2, category=category2)

        response = api_client.get(f'/api/catalog/products/?category__slug={category1.slug}')
        assert response.status_code == 200
        assert len(response.data['results']) == 3

    def test_search_products(self, api_client):
        ProductFactory(name='Red Shirt', description='Comfortable cotton shirt')
        ProductFactory(name='Blue Jeans', description='Durable denim')

        response = api_client.get('/api/catalog/products/?search=Red')
        assert response.status_code == 200
        assert len(response.data['results']) == 1

    def test_product_price_validation(self, api_client, admin_client):
        category = CategoryFactory()
        data = {
            'name': 'Test Product',
            'category_id': category.id,
            'price': -10,
            'inventory_count': 5,
        }
        response = admin_client.post('/api/catalog/products/', data)
        assert response.status_code == 400
        assert 'price' in response.data['errors']

    def test_list_categories(self, api_client):
        CategoryFactory.create_batch(3)
        response = api_client.get('/api/catalog/categories/')
        assert response.status_code == 200
        assert len(response.data['results']) == 3
