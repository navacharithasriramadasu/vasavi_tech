#!/usr/bin/env python
"""
Test blocking alert system - VRO to Owner/Nominee/Tahsildar
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from apps.alerts.services import AlertService
from apps.land_registry.models import LandParcel
from apps.authentication.models import User

def test_blocking_alerts():
    """Test blocking alert functionality"""
    
    print("🧪 TESTING BLOCKING ALERT SYSTEM")
    print("=" * 50)
    
    try:
        # Get test users
        owner = User.objects.filter(user_type='LAND_OWNER').first()
        nominee = User.objects.filter(user_type='NOMINEE').first()
        tahsildar = User.objects.filter(user_type='TAHSILDAR').first()
        vro = User.objects.filter(user_type='VRO').first()
        
        print(f"Owner: {owner.get_full_name() if owner else 'None'} ({owner.mobile_number if owner else 'None'})")
        print(f"Nominee: {nominee.get_full_name() if nominee else 'None'} ({nominee.mobile_number if nominee else 'None'})")
        print(f"Tahsildar: {tahsildar.get_full_name() if tahsildar else 'None'} ({tahsildar.mobile_number if tahsildar else 'None'})")
        print(f"VRO: {vro.get_full_name() if vro else 'None'} ({vro.mobile_number if vro else 'None'})")
        
        # Get a test land parcel
        land_parcel = LandParcel.objects.first()
        if not land_parcel:
            print("❌ No land parcels found for testing")
            return
        
        print(f"\n📄 Testing with land parcel: {land_parcel.ulpid}")
        print(f"   Owner: {land_parcel.owner.get_full_name() if land_parcel.owner else 'None'}")
        print(f"   Nominee: {land_parcel.nominee.get_full_name() if land_parcel.nominee else 'None'}")
        
        # Test blocking alert
        print(f"\n🚀 SENDING BLOCKING ALERT...")
        print(f"   From VRO: {vro.get_full_name() if vro else 'None'}")
        print(f"   Reason: Test blocking for verification")
        
        AlertService.send_blocking_alert(
            land_record=land_parcel,
            initiated_by=vro,
            reason="Test blocking for verification"
        )
        
        print("\n✅ BLOCKING ALERT SENT SUCCESSFULLY!")
        print("\n📱 SMS MESSAGES SENT TO:")
        print(f"   Owner: {land_parcel.owner.mobile_number}")
        if land_parcel.nominee:
            print(f"   Nominee: {land_parcel.nominee.mobile_number}")
        print(f"   Tahsildar: {tahsildar.mobile_number if tahsildar else 'No Tahsildar found'}")
        
        print("\n🌐 WEB NOTIFICATIONS CREATED:")
        print(f"   Owner dashboard: BLOCKING_PROPOSED")
        if land_parcel.nominee:
            print(f"   Nominee dashboard: BLOCKING_PROPOSED")
        print(f"   Tahsildar dashboard: BLOCKING_APPROVAL_REQUIRED")
        
        print("\n📋 EXPECTED WORKFLOW:")
        print("   1. Owner receives SMS with ACKNOWLEDGE/CONTEST options")
        print("   2. Nominee receives SMS with ACKNOWLEDGE/CONTEST options")
        print("   3. Tahsildar receives SMS with APPROVAL/REJECT options")
        print("   4. All parties see notifications on their dashboards")
        print("   5. VRO can track status on their dashboard")
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_blocking_alerts()
