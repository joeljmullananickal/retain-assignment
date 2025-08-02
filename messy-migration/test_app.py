import pytest
import json
import tempfile
import os
import app
from database import DatabaseManager
from utils import hash_password

@pytest.fixture
def client():
    """Create a test client for the Flask application"""
    # Create a temporary database for testing
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_db:
        test_db_path = tmp_db.name
    
    # Configure app for testing
    app.app.config['TESTING'] = True
    app.app.config['DATABASE_PATH'] = test_db_path
    
    # Reinitialize the database manager with test database
    from database import DatabaseManager
    from models import UserService
    
    # Create new instances with test database
    test_db_manager = DatabaseManager(test_db_path)
    test_db_manager.init_database()
    
    # Update the global instances in app
    app.db_manager = test_db_manager
    app.user_service = UserService(test_db_manager)
    
    with app.app.test_client() as client:
        yield client
    
    # Clean up temporary database
    os.unlink(test_db_path)

@pytest.fixture
def sample_user():
    """Sample user data for testing"""
    return {
        'name': 'Test User',
        'email': 'test@example.com',
        'password': 'testpass123'
    }

def test_health_check(client):
    """Test health check endpoint"""
    response = client.get('/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'
    assert 'User Management System API' in data['message']

def test_create_user(client, sample_user):
    """Test user creation"""
    response = client.post('/users',
                          data=json.dumps(sample_user),
                          content_type='application/json')
    assert response.status_code == 201
    data = json.loads(response.data)
    assert not data['error']
    assert data['message'] == 'User created successfully'
    assert 'data' in data
    assert data['data']['name'] == sample_user['name']
    assert data['data']['email'] == sample_user['email']

def test_create_user_invalid_json(client):
    """Test user creation with invalid JSON"""
    response = client.post('/users',
                          data='invalid json',
                          content_type='application/json')
    assert response.status_code == 500  # Server error for malformed JSON
    data = json.loads(response.data)
    assert data['error']

def test_create_user_missing_fields(client):
    """Test user creation with missing required fields"""
    incomplete_user = {'name': 'Test User'}  # Missing email and password
    response = client.post('/users',
                          data=json.dumps(incomplete_user),
                          content_type='application/json')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['error']

def test_get_all_users(client, sample_user):
    """Test getting all users"""
    # First create a user
    client.post('/users',
                data=json.dumps(sample_user),
                content_type='application/json')
    
    # Then get all users
    response = client.get('/users')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert not data['error']
    assert 'data' in data
    assert len(data['data']) >= 1

def test_get_user_by_id(client, sample_user):
    """Test getting user by ID"""
    # First create a user
    create_response = client.post('/users',
                                 data=json.dumps(sample_user),
                                 content_type='application/json')
    create_data = json.loads(create_response.data)
    user_id = create_data['data']['id']
    
    # Then get the user by ID
    response = client.get(f'/user/{user_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert not data['error']
    assert data['data']['id'] == user_id
    assert data['data']['name'] == sample_user['name']

def test_get_user_not_found(client):
    """Test getting non-existent user"""
    response = client.get('/user/999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']

def test_update_user(client, sample_user):
    """Test updating user"""
    # First create a user
    create_response = client.post('/users',
                                 data=json.dumps(sample_user),
                                 content_type='application/json')
    create_data = json.loads(create_response.data)
    user_id = create_data['data']['id']
    
    # Then update the user
    update_data = {'name': 'Updated Name'}
    response = client.put(f'/user/{user_id}',
                         data=json.dumps(update_data),
                         content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert not data['error']
    assert data['data']['name'] == 'Updated Name'

def test_delete_user(client, sample_user):
    """Test deleting user"""
    # First create a user
    create_response = client.post('/users',
                                 data=json.dumps(sample_user),
                                 content_type='application/json')
    create_data = json.loads(create_response.data)
    user_id = create_data['data']['id']
    
    # Then delete the user
    response = client.delete(f'/user/{user_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert not data['error']
    
    # Verify user is deleted
    get_response = client.get(f'/user/{user_id}')
    assert get_response.status_code == 404

def test_search_users(client, sample_user):
    """Test searching users by name"""
    # First create a user
    client.post('/users',
                data=json.dumps(sample_user),
                content_type='application/json')
    
    # Then search for the user
    response = client.get('/search?name=Test')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert not data['error']
    assert len(data['data']) >= 1

def test_login_success(client, sample_user):
    """Test successful login"""
    # First create a user
    client.post('/users',
                data=json.dumps(sample_user),
                content_type='application/json')
    
    # Then login
    login_data = {
        'email': sample_user['email'],
        'password': sample_user['password']
    }
    response = client.post('/login',
                          data=json.dumps(login_data),
                          content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert not data['error']
    assert data['message'] == 'Login successful'

def test_login_invalid_credentials(client):
    """Test login with invalid credentials"""
    login_data = {
        'email': 'nonexistent@example.com',
        'password': 'wrongpassword'
    }
    response = client.post('/login',
                          data=json.dumps(login_data),
                          content_type='application/json')
    assert response.status_code == 401
    data = json.loads(response.data)
    assert data['error']

def test_404_error(client):
    """Test 404 error handling"""
    response = client.get('/nonexistent')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['error']

if __name__ == '__main__':
    pytest.main([__file__]) 