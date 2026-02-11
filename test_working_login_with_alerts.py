#!/usr/bin/env python
"""
Test WORKING login with alerts
"""

import requests
import json

# Test data with realistic owner number
test_data = {
    "mobile_number": "8341590704",
    "password": "password123"
}

# Test WORKING login with alerts endpoint
url = "http://127.0.0.1:8001/login/"

try:
    print("Testing WORKING login with alerts...")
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
        print("WORKING LOGIN WITH ALERTS SUCCESSFUL!")
        data = response.json()
        print(f"Success: {data.get('success', 'N/A')}")
        print(f"Message: {data.get('message', 'N/A')}")
        print(f"User Type: {data.get('user_type', 'N/A')}")
        print(f"User ID: {data.get('user_id', 'N/A')}")
        print(f"Full Name: {data.get('full_name', 'N/A')}")
        print(f"Alert Sent: {data.get('alert_sent', 'N/A')}")
        print(f"OTP Sent: {data.get('otp_sent', 'N/A')}")
        print("\nWORKING LOGIN WITH ALERTS IS WORKING!")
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
