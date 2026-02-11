#!/usr/bin/env python
"""
Test blocking alerts with SMS
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from apps.workflows.models import BlockingRequest
from apps.land_registry.models import LandParcel
from apps.authentication.models import User
from apps.alerts.services import AlertService

def test_blocking_sms_alerts():
    """Test blocking alerts with SMS"""
    
    print("TESTING BLOCKING SMS ALERTS")
    print("=" * 40)
    
    try:
        # Get test data
        vro_user = User.objects.filter(user_type='VRO').first()
        land_parcel = LandParcel.objects.first()
        
        if not vro_user or not land_parcel:
            print("Missing test data")
            return
        
        print(f"VRO: {vro_user.get_full_name()} ({vro_user.mobile_number})")
        print(f"Land: {land_parcel.ulpid}")
        print(f"Owner: {land_parcel.current_owner.mobile_number}")
        
        # Test blocking alert
        print("\n1. TESTING BLOCKING ALERT:")
        try:
            AlertService.send_blocking_alert(land_parcel, vro_user, 'Test blocking reason')
            print("✅ Blocking alert test completed")
        except Exception as e:
            print(f"❌ Alert error: {str(e)}")
        
        # Test direct SMS
        print("\n2. TESTING DIRECT SMS:")
        try:
            from apps.alerts.utils import send_sms
            result = send_sms('8341590704', 'Test SMS from ILRS - Blocking Alert')
            print(f"✅ SMS test result: {result}")
        except Exception as e:
            print(f"❌ SMS test error: {str(e)}")
        
        print("\n" + "=" * 40)
        print("SMS STATUS CHECK:")
        
        # Check if any API keys are configured
        textlocal_key = os.environ.get('TEXTLOCAL_API_KEY', '')
        gupshup_key = os.environ.get('GUPSHUP_API_KEY', '')
        fast2sms_key = os.environ.get('FAST2SMS_API_KEY', '')
        
        if textlocal_key:
            print("✅ TextLocal API key configured")
        elif gupshup_key:
            print("✅ GupShup API key configured")
        elif fast2sms_key:
            print("⚠️ Fast2SMS API key configured (requires payment)")
        else:
            print("❌ No SMS API keys configured")
            print("📝 SMS will be logged to console only")
        
        print("\n📱 EXPECTED SMS ALERTS:")
        print(f"Owner (8341590704): Record blocking proposed...")
        print(f"Tahsildar (9876543212): APPROVAL REQUIRED...")
        
        print("\n🎯 TO TEST REAL SMS:")
        print("1. Get FREE API key from:")
        print("   - TextLocal: https://www.textlocal.in/free-trial/")
        print("   - GupShup: https://www.smsgupshup.com/")
        print("2. Set environment variable:")
        print("   - Windows: set TEXTLOCAL_API_KEY=your_api_key")
        print("3. Restart Django server")
        print("4. Test blocking submission")
        
    except Exception as e:
        print(f"❌ Test error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_blocking_sms_alerts()
