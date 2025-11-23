import pytest
from app import create_app

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health(client):
    """Test the /health endpoint returns 200 and expected content."""
    response = client.get('/health')
    assert response.status_code == 200
    assert b'ok' in response.data

def test_loans_list(client):
    """Test the /api/loans endpoint response."""
    response = client.get('/api/loans')
    assert response.status_code == 200
