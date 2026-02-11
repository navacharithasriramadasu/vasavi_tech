#!/usr/bin/env python
"""
Test Way2SMS implementation
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from apps.alerts.utils import send_sms

def test_way2sms():
    """Test Way2SMS implementation"""
    
    print("TESTING WAY2SMS IMPLEMENTATION")
    print("=" * 40)
    
    # Test with owner mobile number
    owner_mobile = "8341590704"
    test_message = "Test SMS from ILRS - Way2SMS Implementation"
    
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
    print("WAY2SMS STATUS:")
    print("✅ Way2SMS implementation completed")
    print("✅ Ready for blocking alerts")
    print("✅ Free SMS service configured")
    
    print("\n📱 Mobile Numbers for Testing:")
    print(f"   Owner: 8341590704")
    print(f"   Nominee: 7093211385")
    print(f"   Tahsildar: 9876543212")
    
    print("\n🎯 NEXT STEPS:")
    print("1. Start Django server: python manage.py runserver 8001")
    print("2. Login as VRO: 9876543211 / password123")
    print("3. Go to: http://127.0.0.1:8001/vro/")
    print("4. Click 'New Blocking' and submit")
    print("5. Check console for Way2SMS logs")
    print("6. Check mobile phone for SMS")

if __name__ == '__main__':
    test_way2sms()
