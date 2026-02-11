#!/usr/bin/env python
"""
Simple test of blocking submission workflow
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

def test_blocking_simple():
    """Test blocking workflow without unicode issues"""
    
    print("BLOCKING WORKFLOW TEST")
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
        
        # Test 1: Create blocking request
        print("\n1. CREATING BLOCKING REQUEST:")
        blocking = BlockingRequest.objects.create(
            land_parcel=land_parcel,
            blocking_reason='DISPUTE',
            written_justification='Test blocking for verification',
            legal_reference_number='TEST-001',
            initiated_by=vro_user,
            status='PROPOSED'
        )
        print(f"Created blocking request: {blocking.id}")
        
        # Test 2: Send alerts
        print("\n2. SENDING ALERTS:")
        try:
            AlertService.send_blocking_alert(land_parcel, vro_user, 'Test blocking reason')
            print("Alerts sent successfully")
        except Exception as e:
            print(f"Alert error: {str(e)}")
        
        # Test 3: Verify blocking request
        print("\n3. VERIFYING BLOCKING REQUEST:")
        blocking.refresh_from_db()
        print(f"Status: {blocking.status}")
        print(f"Reason: {blocking.blocking_reason}")
        print(f"Initiated by: {blocking.initiated_by.get_full_name()}")
        
        # Test 4: Check SMS functionality
        print("\n4. TESTING SMS FUNCTIONALITY:")
        try:
            from apps.alerts.utils import send_sms
            result = send_sms('8341590704', 'Test message for verification')
            print(f"SMS test result: {result}")
        except Exception as e:
            print(f"SMS test error: {str(e)}")
        
        print("\n" + "=" * 40)
        print("MANUAL TESTING INSTRUCTIONS:")
        print("1. Start server: python manage.py runserver 8001")
        print("2. Login as VRO: 9876543211 / password123")
        print("3. Go to: http://127.0.0.1:8001/vro/")
        print("4. Click 'New Blocking'")
        print("5. Enter ULPID: TS-2023-RR-CHV-001-001")
        print("6. Fill form and submit")
        print("7. Check console for success messages")
        print("8. Check browser Network tab for API response")
        
        print("\nEXPECTED SMS ALERTS:")
        print(f"Owner (8341590704): Record blocking proposed...")
        print(f"Tahsildar (9876543212): APPROVAL REQUIRED...")
        
        print("\nALL SYSTEMS READY FOR TESTING!")
        
    except Exception as e:
        print(f"Test error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_blocking_simple()
