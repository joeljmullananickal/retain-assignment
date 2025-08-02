import pytest
import json
from app.main import app, url_shortener

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def clear_data():
    """Clear URL shortener data before each test"""
    url_shortener.url_mappings.clear()
    url_shortener.reverse_mappings.clear()

def test_health_check(client):
    """Test health check endpoint"""
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'URL Shortener API'

def test_api_health(client):
    """Test API health endpoint"""
    response = client.get('/api/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'ok'
    assert 'URL Shortener API is running' in data['message']

def test_shorten_url_success(client, clear_data):
    """Test successful URL shortening"""
    url_data = {'url': 'https://www.example.com/very/long/url'}
    response = client.post('/api/shorten', 
                          data=json.dumps(url_data),
                          content_type='application/json')
    
    assert response.status_code == 201
    data = response.get_json()
    assert 'short_code' in data
    assert 'short_url' in data
    assert len(data['short_code']) == 6
    assert data['short_code'].isalnum()
    assert 'http://localhost/' in data['short_url']

def test_shorten_url_missing_url(client):
    """Test URL shortening with missing URL"""
    response = client.post('/api/shorten',
                          data=json.dumps({}),
                          content_type='application/json')
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
    assert 'Missing URL' in data['error']

def test_shorten_url_invalid_url(client):
    """Test URL shortening with invalid URL"""
    url_data = {'url': 'not-a-valid-url'}
    response = client.post('/api/shorten',
                          data=json.dumps(url_data),
                          content_type='application/json')
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
    assert 'Invalid URL format' in data['error']

def test_shorten_url_duplicate(client, clear_data):
    """Test shortening the same URL twice"""
    url_data = {'url': 'https://www.example.com/duplicate'}
    
    # First request
    response1 = client.post('/api/shorten',
                           data=json.dumps(url_data),
                           content_type='application/json')
    assert response1.status_code == 201
    
    # Second request with same URL
    response2 = client.post('/api/shorten',
                           data=json.dumps(url_data),
                           content_type='application/json')
    assert response2.status_code == 200
    data = response2.get_json()
    assert 'message' in data
    assert 'URL already shortened' in data['message']

def test_redirect_success(client, clear_data):
    """Test successful URL redirect"""
    # First create a short URL
    url_data = {'url': 'https://www.example.com/redirect-test'}
    shorten_response = client.post('/api/shorten',
                                  data=json.dumps(url_data),
                                  content_type='application/json')
    short_code = shorten_response.get_json()['short_code']
    
    # Test redirect
    response = client.get(f'/{short_code}')
    assert response.status_code == 302
    assert response.location == 'https://www.example.com/redirect-test'

def test_redirect_invalid_code(client):
    """Test redirect with invalid short code"""
    response = client.get('/invalid')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data
    assert 'Invalid short code format' in data['error']

def test_redirect_nonexistent_code(client):
    """Test redirect with non-existent short code"""
    response = client.get('/abc123')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data
    assert 'Short code not found' in data['error']

def test_get_stats_success(client, clear_data):
    """Test getting stats for a short URL"""
    # First create a short URL
    url_data = {'url': 'https://www.example.com/stats-test'}
    shorten_response = client.post('/api/shorten',
                                  data=json.dumps(url_data),
                                  content_type='application/json')
    short_code = shorten_response.get_json()['short_code']
    
    # Get stats before any clicks
    response = client.get(f'/api/stats/{short_code}')
    assert response.status_code == 200
    data = response.get_json()
    assert data['url'] == 'https://www.example.com/stats-test'
    assert data['clicks'] == 0
    assert 'created_at' in data
    
    # Click the URL
    client.get(f'/{short_code}')
    
    # Get stats after click
    response2 = client.get(f'/api/stats/{short_code}')
    assert response2.status_code == 200
    data2 = response2.get_json()
    assert data2['clicks'] == 1

def test_get_stats_invalid_code(client):
    """Test getting stats with invalid short code"""
    response = client.get('/api/stats/invalid')
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
    assert 'Invalid short code format' in data['error']

def test_get_stats_nonexistent_code(client):
    """Test getting stats for non-existent short code"""
    response = client.get('/api/stats/abc123')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data
    assert 'Short code not found' in data['error']

def test_concurrent_requests(client, clear_data):
    """Test handling of concurrent requests"""
    # Test concurrent requests by making multiple requests sequentially
    # This avoids threading issues with Flask test client
    results = []
    
    for i in range(5):
        url_data = {'url': f'https://www.example.com/concurrent-{i}'}
        response = client.post('/api/shorten',
                              data=json.dumps(url_data),
                              content_type='application/json')
        results.append(response.status_code)
    
    # All requests should succeed
    assert all(status == 201 for status in results)
    assert len(results) == 5

def test_url_normalization(client, clear_data):
    """Test URL normalization (adding https:// if missing)"""
    url_data = {'url': 'www.example.com'}
    response = client.post('/api/shorten',
                          data=json.dumps(url_data),
                          content_type='application/json')
    
    assert response.status_code == 201
    data = response.get_json()
    short_code = data['short_code']
    
    # Check that the redirect goes to the normalized URL
    redirect_response = client.get(f'/{short_code}')
    assert redirect_response.location == 'https://www.example.com'

def test_error_handlers(client):
    """Test error handlers"""
    # Test 404
    response = client.get('/nonexistent/endpoint')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data
    
    # Test 405 (method not allowed)
    response = client.post('/')
    assert response.status_code == 405
    data = response.get_json()
    assert 'error' in data