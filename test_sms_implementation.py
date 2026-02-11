#!/usr/bin/env python
"""
Test the new SMS implementation
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from apps.alerts.utils import send_sms

def test_sms_implementation():
    """Test the SMS implementation"""
    
    print("TESTING SMS IMPLEMENTATION")
    print("=" * 40)
    
    # Test with owner mobile number
    owner_mobile = "8341590704"
    test_message = "Test SMS from ILRS System - Blocking Alert Test"
    
    print(f"Testing SMS to: {owner_mobile}")
    print(f"Message: {test_message}")
    
    result = send_sms(owner_mobile, test_message)
    
    print(f"\nResult: {result}")
    
    if result['success']:
        print("SUCCESS: SMS sent successfully!")
        print(f"Message ID: {result.get('message_id')}")
        print(f"Method: {result.get('method')}")
    else:
        print("FAILED: SMS not sent")
        print(f"Error: {result.get('error')}")
    
    print("\n" + "=" * 40)
    print("SMS IMPLEMENTATION STATUS:")
    
    # Check if API key is configured
    api_key = os.environ.get('FAST2SMS_API_KEY', '')
    if api_key:
        print("✅ Fast2SMS API key is configured")
        print("✅ Real SMS will be sent")
    else:
        print("❌ Fast2SMS API key not configured")
        print("📝 SMS will be logged to console only")
        print("💡 To enable real SMS:")
        print("   1. Get API key from https://www.fast2sms.com/")
        print("   2. Set FAST2SMS_API_KEY environment variable")
        print("   3. Restart Django server")
    
    print("\n📱 Mobile Numbers for Testing:")
    print(f"   Owner: 8341590704")
    print(f"   Nominee: 7093211385")
    print(f"   Tahsildar: 9876543212")

if __name__ == '__main__':
    test_sms_implementation()
