#!/usr/bin/env python
"""
Test IMMEDIATE login endpoint
"""

import requests
import json

# Test data with realistic owner number
test_data = {
    "mobile_number": "8341590704",
    "password": "password123"
}

# Test IMMEDIATE login endpoint
url = "http://127.0.0.1:8001/api/immediate-login/"

try:
    print("Testing IMMEDIATE login endpoint...")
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
        print("LOGIN SUCCESSFUL!")
        data = response.json()
        print(f"Access Token: {data.get('access', 'N/A')}")
        print(f"User Type: {data.get('user_type', 'N/A')}")
        print(f"User ID: {data.get('user_id', 'N/A')}")
        print(f"Full Name: {data.get('full_name', 'N/A')}")
        print("\nIMMEDIATE LOGIN IS WORKING!")
        print("Use these credentials in browser:")
        print(f"Mobile: 8341590704")
        print(f"Password: password123")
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
