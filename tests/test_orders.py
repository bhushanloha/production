import pytest
from tests.factories import OrderFactory, ProductFactory, UserFactory


@pytest.mark.django_db
class TestOrders:
    def test_create_order(self, authenticated_client, user):
        product = ProductFactory(price=100, inventory_count=10)
        data = {
            'items': [
                {'product_id': product.id, 'quantity': 2},
            ],
        }
        response = authenticated_client.post('/api/orders/orders/', data, format='json')
        assert response.status_code == 201
        assert response.data['total_amount'] == '200.00'

    def test_list_user_orders(self, authenticated_client, user):
        OrderFactory.create_batch(3, user=user)
        response = authenticated_client.get('/api/orders/orders/')
        assert response.status_code == 200
        assert len(response.data['results']) == 3

    def test_order_filtering(self, authenticated_client, user):
        order1 = OrderFactory(user=user, status='completed')
        order2 = OrderFactory(user=user, status='pending')

        response = authenticated_client.get('/api/orders/orders/?status=completed')
        assert response.status_code == 200

    def test_create_order_unauthenticated(self, api_client):
        product = ProductFactory()
        data = {
            'items': [
                {'product_id': product.id, 'quantity': 1},
            ],
        }
        response = api_client.post('/api/orders/orders/', data, format='json')
        assert response.status_code == 401

    def test_admin_view_all_orders(self, admin_client):
        user1 = UserFactory()
        user2 = UserFactory()
        OrderFactory(user=user1)
        OrderFactory(user=user2)

        response = admin_client.get('/api/orders/orders/')
        assert response.status_code == 200
        assert len(response.data['results']) == 2
