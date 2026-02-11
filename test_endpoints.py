#!/usr/bin/env python
"""
Test all login endpoints to find working one
"""

import requests
import json

def test_all_endpoints():
    """Test all possible login endpoints"""
    
    test_data = {
        "mobile_number": "8341590704",
        "password": "password123"
    }
    
    endpoints = [
        'http://127.0.0.1:8001/api/working-login/',
        'http://127.0.0.1:8001/api/auth/token/',
        'http://127.0.0.1:8001/api/auth/login/',
        'http://127.0.0.1:8001/login/',
        'http://127.0.0.1:8001/accounts/login/'
    ]
    
    print("Testing all login endpoints...")
    print("=" * 50)
    
    for endpoint in endpoints:
        try:
            print(f"\nTesting: {endpoint}")
            
            response = requests.post(
                endpoint,
                json=test_data,
                headers={'Content-Type': 'application/json'},
                timeout=5
            )
            
            print(f"Status: {response.status_code}")
            print(f"Headers: {dict(response.headers)}")
            print(f"Response: {response.text[:200]}...")
            
            if response.status_code == 200:
                print("✅ SUCCESS - This endpoint works!")
                data = response.json()
                print(f"User: {data.get('full_name', 'N/A')} ({data.get('user_type', 'N/A')})")
                return endpoint
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection Error")
        except requests.exceptions.Timeout:
            print("❌ Timeout Error")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    print("\n" + "=" * 50)
    print("No working endpoint found. Server may need restart.")

if __name__ == '__main__':
    test_all_endpoints()
