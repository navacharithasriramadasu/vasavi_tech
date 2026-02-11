#!/usr/bin/env python
"""
Test SMS with actual API key
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

# Set API key
os.environ['FAST2SMS_API_KEY'] = 'BSnE9i2c4dPU7sOQoyH3bjRgZD1WAaJYrILqxFzmkvKptGfC0M7Ql9u5bFS3qdMspmHEKo8wAkVYv2Bf'

from apps.alerts.utils import send_sms

def test_sms_with_api():
    """Test SMS with actual API key"""
    
    print("TESTING SMS WITH FAST2SMS API")
    print("=" * 40)
    
    # Test with owner mobile number
    owner_mobile = "8341590704"
    test_message = "Test SMS from ILRS System - Blocking Alert Test"
    
    print(f"API Key: {os.environ.get('FAST2SMS_API_KEY', 'Not set')}")
    print(f"Testing SMS to: {owner_mobile}")
    print(f"Message: {test_message}")
    
    result = send_sms(owner_mobile, test_message)
    
    print(f"\nResult: {result}")
    
    if result['success']:
        print("SUCCESS: SMS sent successfully!")
        print(f"Message ID: {result.get('message_id')}")
        print(f"Method: {result.get('method')}")
        print(f"Status: {result.get('status')}")
    else:
        print("FAILED: SMS not sent")
        print(f"Error: {result.get('error')}")
        print(f"Status Code: {result.get('status_code')}")
    
    print("\n" + "=" * 40)
    print("TEST COMPLETE")
    print("Check your mobile phone for the SMS!")

if __name__ == '__main__':
    test_sms_with_api()
