#!/usr/bin/env python
"""
Test if server is responding
"""

import requests
import json

def test_server():
    """Test basic server connectivity"""
    
    # Test 1: Health check
    try:
        response = requests.get('http://127.0.0.1:8001/health/', timeout=5)
        print(f"Health check: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Health check failed: {e}")
        return False
    
    # Test 2: Quick login endpoint
    try:
        test_data = {
            "mobile_number": "8341590704",
            "password": "password123"
        }
        
        response = requests.post(
            'http://127.0.0.1:8001/api/quick-login/',
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        print(f"Login test: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("LOGIN WORKING!")
            return True
        else:
            print("Login failed")
            return False
            
    except Exception as e:
        print(f"Login test failed: {e}")
        return False

if __name__ == '__main__':
    print("Testing server connectivity...")
    test_server()
