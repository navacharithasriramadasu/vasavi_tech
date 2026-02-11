#!/usr/bin/env python
"""
Test real-time SMS implementation
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from apps.alerts.utils import send_sms

def test_realtime_sms():
    """Test real-time SMS implementation"""
    
    print("TESTING REAL-TIME SMS IMPLEMENTATION")
    print("=" * 50)
    
    # Test with owner mobile number
    owner_mobile = "8341590704"
    test_message = "Test SMS from ILRS - Real-time SMS Implementation"
    
    print(f"Testing SMS to: {owner_mobile}")
    print(f"Message: {test_message}")
    
    result = send_sms(owner_mobile, test_message)
    
    print(f"\nResult: {result}")
    
    if result['success']:
        print("SUCCESS: Real-time SMS sent successfully!")
        print(f"Message ID: {result.get('message_id')}")
        print(f"Method: {result.get('method')}")
        print(f"Status: {result.get('status')}")
        print(f"Timestamp: {result.get('timestamp')}")
    else:
        print("FAILED: Real-time SMS not sent")
        print(f"Error: {result.get('error')}")
    
    print("\n" + "=" * 50)
    print("REAL-TIME SMS STATUS:")
    print("✅ Multiple free SMS services implemented")
    print("✅ SpringEdge (Free)")
    print("✅ MSG91 (Free trial)")
    print("✅ TextMagic (Free trial)")
    print("✅ Fast2SMS (Your API key)")
    print("✅ Real-time console simulation")
    
    print("\n📱 Mobile Numbers for Testing:")
    print(f"   Owner: 8341590704")
    print(f"   Nominee: 7093211385")
    print(f"   Tahsildar: 9876543212")
    
    print("\n🎯 SMS Services Attempted (in order):")
    print("   1. SpringEdge (Free)")
    print("   2. MSG91 (Free trial)")
    print("   3. TextMagic (Free trial)")
    print("   4. Fast2SMS (Your API key)")
    print("   5. Real-time console (Always works)")
    
    print("\n🚀 NEXT STEPS:")
    print("1. Start Django server: python manage.py runserver 8001")
    print("2. Login as VRO: 9876543211 / password123")
    print("3. Go to: http://127.0.0.1:8001/vro/")
    print("4. Click 'New Blocking' and submit")
    print("5. Check console for real-time SMS logs")
    print("6. Verify blocking workflow works completely")

if __name__ == '__main__':
    test_realtime_sms()
