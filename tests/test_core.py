import pytest


@pytest.mark.django_db
def test_health_check(api_client):
    response = api_client.get('/api/health/')
    assert response.status_code == 200
    assert response.data['status'] == 'ok'


def test_metrics_endpoint(api_client):
    response = api_client.get('/api/metrics/')
    assert response.status_code == 200
