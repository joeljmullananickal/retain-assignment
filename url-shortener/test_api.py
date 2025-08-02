#!/usr/bin/env python3
"""
Simple API test script to verify the URL shortener works correctly.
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

def test_shorten_url():
    """Test URL shortening"""
    print("Testing URL shortening...")
    url_data = {
        "url": "https://www.example.com/very/long/url/that/needs/shortening"
    }
    response = requests.post(f"{BASE_URL}/api/shorten", json=url_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()
    return response.json().get('short_code')

def test_redirect(short_code):
    """Test URL redirect"""
    print(f"Testing redirect for short code: {short_code}")
    response = requests.get(f"{BASE_URL}/{short_code}", allow_redirects=False)
    print(f"Status: {response.status_code}")
    print(f"Redirect location: {response.headers.get('Location')}")
    print()

def test_get_stats(short_code):
    """Test getting stats"""
    print(f"Testing stats for short code: {short_code}")
    response = requests.get(f"{BASE_URL}/api/stats/{short_code}")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_duplicate_url():
    """Test shortening the same URL twice"""
    print("Testing duplicate URL shortening...")
    url_data = {"url": "https://www.example.com/duplicate-test"}
    
    # First request
    response1 = requests.post(f"{BASE_URL}/api/shorten", json=url_data)
    print(f"First request status: {response1.status_code}")
    print(f"First response: {response1.json()}")
    
    # Second request
    response2 = requests.post(f"{BASE_URL}/api/shorten", json=url_data)
    print(f"Second request status: {response2.status_code}")
    print(f"Second response: {response2.json()}")
    print()

def test_invalid_url():
    """Test invalid URL handling"""
    print("Testing invalid URL...")
    url_data = {"url": "not-a-valid-url"}
    response = requests.post(f"{BASE_URL}/api/shorten", json=url_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def main():
    """Run all tests"""
    print("Starting URL Shortener API tests...")
    print("=" * 50)
    
    try:
        # Test health check
        test_health_check()
        
        # Test URL shortening
        short_code = test_shorten_url()
        
        if short_code:
            # Test redirect
            test_redirect(short_code)
            
            # Test stats before click
            test_get_stats(short_code)
            
            # Test redirect again (to increment clicks)
            test_redirect(short_code)
            
            # Test stats after click
            test_get_stats(short_code)
        
        # Test duplicate URL
        test_duplicate_url()
        
        # Test invalid URL
        test_invalid_url()
        
        print("All tests completed successfully!")
        
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API. Make sure the server is running on http://localhost:5000")
    except Exception as e:
        print(f"Error during testing: {e}")

if __name__ == "__main__":
    main() 