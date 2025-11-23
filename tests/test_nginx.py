import requests

def test_nginx_proxy():
    """Check Nginx is proxying requests to backend."""
    url = 'http://localhost/health'  # or your Nginx URL
    response = requests.get(url)
    assert response.status_code == 200
    