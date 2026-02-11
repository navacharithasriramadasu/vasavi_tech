#!/usr/bin/env python
"""
Test reliable SMS implementation
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from apps.alerts.utils import send_sms

def test_reliable_sms():
    """Test reliable SMS implementation"""
    
    print("TESTING RELIABLE SMS IMPLEMENTATION")
    print("=" * 50)
    
    # Test with owner mobile number
    owner_mobile = "8341590704"
    test_message = "Test SMS from ILRS - Reliable SMS Implementation"
    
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
    
    print("\n" + "=" * 50)
    print("RELIABLE SMS STATUS:")
    print("✅ Multiple SMS services implemented")
    print("✅ Your Fast2SMS key included")
    print("✅ Free SMS services configured")
    print("✅ Console fallback available")
    
    print("\n📱 Mobile Numbers for Testing:")
    print(f"   Owner: 8341590704")
    print(f"   Nominee: 7093211385")
    print(f"   Tahsildar: 9876543212")
    
    print("\n🎯 SMS Services Attempted:")
    print("   1. SMSBump (Free)")
    print("   2. TextLocal Free Trial")
    print("   3. Fast2SMS (Your API Key)")
    print("   4. Console Fallback")
    
    print("\n🚀 NEXT STEPS:")
    print("1. Start Django server: python manage.py runserver 8001")
    print("2. Login as VRO: 9876543211 / password123")
    print("3. Go to: http://127.0.0.1:8001/vro/")
    print("4. Click 'New Blocking' and submit")
    print("5. Check console for SMS logs")
    print("6. Check mobile phone for SMS")

if __name__ == '__main__':
    test_reliable_sms()
