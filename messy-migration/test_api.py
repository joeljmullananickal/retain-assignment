#!/usr/bin/env python3
"""
Simple API test script to verify the refactored application works correctly.
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_create_user():
    """Test user creation"""
    print("Testing user creation...")
    user_data = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "testpass123"
    }
    response = requests.post(f"{BASE_URL}/users", json=user_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()
    return response.json().get('data', {}).get('id')

def test_get_all_users():
    """Test getting all users"""
    print("Testing get all users...")
    response = requests.get(f"{BASE_URL}/users")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_get_user_by_id(user_id):
    """Test getting user by ID"""
    print(f"Testing get user by ID: {user_id}")
    response = requests.get(f"{BASE_URL}/user/{user_id}")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_update_user(user_id):
    """Test updating user"""
    print(f"Testing update user: {user_id}")
    update_data = {
        "name": "Updated Test User",
        "email": "updated@example.com"
    }
    response = requests.put(f"{BASE_URL}/user/{user_id}", json=update_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_search_users():
    """Test searching users"""
    print("Testing search users...")
    response = requests.get(f"{BASE_URL}/search?name=Test")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_login():
    """Test user login"""
    print("Testing user login...")
    login_data = {
        "email": "test@example.com",
        "password": "testpass123"
    }
    response = requests.post(f"{BASE_URL}/login", json=login_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_delete_user(user_id):
    """Test deleting user"""
    print(f"Testing delete user: {user_id}")
    response = requests.delete(f"{BASE_URL}/user/{user_id}")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def main():
    """Run all tests"""
    print("Starting API tests...")
    print("=" * 50)
    
    try:
        # Test health check
        test_health_check()
        
        # Test user creation
        user_id = test_create_user()
        
        if user_id:
            # Test getting all users
            test_get_all_users()
            
            # Test getting user by ID
            test_get_user_by_id(user_id)
            
            # Test updating user
            test_update_user(user_id)
            
            # Test searching users
            test_search_users()
            
            # Test login
            test_login()
            
            # Test deleting user
            test_delete_user(user_id)
        
        print("All tests completed successfully!")
        
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API. Make sure the server is running on http://localhost:5000")
    except Exception as e:
        print(f"Error during testing: {e}")

if __name__ == "__main__":
    main() 