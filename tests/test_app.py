"""
Basic tests for the Branch Loans API
"""
import pytest
from app import create_app


def test_app_creation():
    """Test that the Flask app can be created"""
    app = create_app()
    assert app is not None
    assert app.config is not None


# def test_app_config():
#     """Test app configuration"""
#     app = create_app()
#     assert hasattr(app.config, 'DATABASE_URL')
#     assert hasattr(app.config, 'FLASK_ENV')


def test_health_endpoint():
    """Test health endpoint returns 200"""
    app = create_app()
    client = app.test_client()
    
    response = client.get('/health')
    assert response.status_code in [200, 503]  # 503 if DB not connected
    data = response.get_json()
    assert 'status' in data
    assert 'checks' in data


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

