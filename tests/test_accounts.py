import pytest
from tests.factories import UserFactory


@pytest.mark.django_db
class TestUserRegistration:
    def test_user_registration(self, api_client):
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'SuperPassword123',
            'password_confirm': 'SuperPassword123',
        }
        response = api_client.post('/api/auth/register/', data)
        assert response.status_code == 201

    def test_user_registration_password_mismatch(self, api_client):
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'SuperPassword123',
            'password_confirm': 'DifferentPassword',
        }
        response = api_client.post('/api/auth/register/', data)
        assert response.status_code == 400
        assert 'password_confirm' in response.data['errors']

    def test_user_registration_weak_password(self, api_client):
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'weak',
            'password_confirm': 'weak',
        }
        response = api_client.post('/api/auth/register/', data)
        assert response.status_code == 400

    def test_user_list_admin_only(self, api_client, admin_client):
        UserFactory.create_batch(3)
        response = api_client.get('/api/accounts/users/')
        assert response.status_code == 403

        response = admin_client.get('/api/accounts/users/')
        assert response.status_code == 200
        assert len(response.data['results']) >= 3
