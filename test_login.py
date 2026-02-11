#!/usr/bin/env python
"""
Test script to verify login API endpoint
"""

import requests
import json

# Test data
test_data = {
    "mobile_number": "8341590704",  # Use realistic owner number
    "password": "password123"
}

# Test the simple login endpoint
url = "http://127.0.0.1:8001/api/auth/simple-login/"

try:
    print("Testing login endpoint...")
    print(f"URL: {url}")
    print(f"Data: {test_data}")
    
    response = requests.post(
        url,
        json=test_data,
        headers={'Content-Type': 'application/json'},
        timeout=10
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Body: {response.text}")
    
    if response.status_code == 200:
        print("Login successful!")
        data = response.json()
        print(f"Access Token: {data.get('access', 'N/A')}")
        print(f"User Type: {data.get('user_type', 'N/A')}")
    else:
        print("Login failed!")
        
except requests.exceptions.ConnectionError:
    print("Connection Error - Server might not be running")
except requests.exceptions.Timeout:
    print("Timeout Error - Server took too long to respond")
except requests.exceptions.RequestException as e:
    print(f"Request Error: {str(e)}")
except Exception as e:
    print(f"Unexpected Error: {str(e)}")
