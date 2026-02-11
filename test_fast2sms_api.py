#!/usr/bin/env python
"""
Test Fast2SMS API with your provided key
"""

import os
import requests

def test_fast2sms_api():
    """Test Fast2SMS API directly"""
    
    print("TESTING FAST2SMS API")
    print("=" * 40)
    
    # Your API key
    api_key = "BSnE9i2c4dPU7sOQoyH3bjRgZD1WAaJYrILqxFzmkvKptGfC0M7Ql9u5bFS3qdMspmHEKo8wAkVYv2Bf"
    
    # Test mobile number
    mobile_number = "8341590704"
    test_message = "Test SMS from ILRS - Fast2SMS API Test"
    
    print(f"API Key: {api_key}")
    print(f"Mobile: {mobile_number}")
    print(f"Message: {test_message}")
    
    # Fast2SMS API endpoint
    url = "https://www.fast2sms.com/dev/bulkV2"
    
    # Prepare payload
    payload = {
        'sender_id': 'ILRS',
        'message': test_message,
        'language': 'english',
        'route': 'v3',
        'numbers': f"91{mobile_number}",
        'flash': '0'
    }
    
    # Headers
    headers = {
        'authorization': api_key,
        'Content-Type': 'application/json'
    }
    
    print(f"\nSending request to: {url}")
    print(f"Payload: {payload}")
    print(f"Headers: {headers}")
    
    try:
        # Make API call
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print(f"Response Body: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ SUCCESS!")
            print(f"Message ID: {data.get('message')}")
            print(f"Status: {data.get('return', [])}")
            print(f"SMS sent successfully to {mobile_number}")
            
            return True
        else:
            print(f"\n❌ FAILED!")
            print(f"HTTP Status: {response.status_code}")
            print(f"Error: {response.text}")
            
            # Check for specific errors
            if "transaction of 100 INR" in response.text:
                print("\n⚠️ FAST2SMS ISSUE:")
                print("Fast2SMS requires a minimum transaction of 100 INR")
                print("before you can use the API route.")
                print("This is a Fast2SMS policy, not an API issue.")
            
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        return False

if __name__ == '__main__':
    test_fast2sms_api()
