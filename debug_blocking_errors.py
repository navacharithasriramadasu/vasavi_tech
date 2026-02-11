#!/usr/bin/env python
"""
Debug blocking submission errors - Check all possible issues
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from apps.workflows.models import BlockingRequest
from apps.land_registry.models import LandParcel
from apps.authentication.models import User

def debug_blocking_submission():
    """Debug all possible blocking submission issues"""
    
    print("🔍 DEBUGGING BLOCKING SUBMISSION ERRORS")
    print("=" * 50)
    
    # Check 1: Verify VRO user exists
    print("\n1. CHECKING VRO USER:")
    try:
        vro_user = User.objects.filter(user_type='VRO', mobile_number='9876543211').first()
        if vro_user:
            print(f"✅ VRO User found: {vro_user.get_full_name()} ({vro_user.mobile_number})")
            print(f"   User ID: {vro_user.id}")
            print(f"   Active: {vro_user.is_active}")
        else:
            print("❌ VRO User not found!")
            print("   Creating VRO user...")
            vro_user = User.objects.create_user(
                username='9876543211',
                mobile_number='9876543211',
                password='password123',
                user_type='VRO',
                first_name='VRO',
                last_name='Officer'
            )
            print(f"✅ Created VRO User: {vro_user.get_full_name()}")
    except Exception as e:
        print(f"❌ VRO User Error: {str(e)}")
    
    # Check 2: Verify land parcels exist
    print("\n2. CHECKING LAND PARCELS:")
    try:
        land_parcels = LandParcel.objects.all()
        if land_parcels.exists():
            print(f"✅ Found {land_parcels.count()} land parcels:")
            for parcel in land_parcels:
                print(f"   ULPID: {parcel.ulpid}")
                print(f"   Owner: {parcel.current_owner.get_full_name()} ({parcel.current_owner.mobile_number})")
                print(f"   Status: {'Blocked' if parcel.is_blocked else 'Active'}")
        else:
            print("❌ No land parcels found!")
            print("   Creating test land parcel...")
            # This would require creating the full hierarchy
    except Exception as e:
        print(f"❌ Land Parcel Error: {str(e)}")
    
    # Check 3: Verify BlockingRequest model
    print("\n3. CHECKING BLOCKING REQUEST MODEL:")
    try:
        # Check if we can create a test blocking request
        if land_parcels.exists() and vro_user:
            test_parcel = land_parcels.first()
            print(f"✅ Testing with parcel: {test_parcel.ulpid}")
            print(f"   Owner: {test_parcel.current_owner.mobile_number}")
            
            # Check field names
            print(f"✅ BlockingRequest fields:")
            for field in BlockingRequest._meta.get_fields():
                print(f"   {field.name}: {field.__class__.__name__}")
                
        else:
            print("❌ Cannot test - no land parcels or VRO user")
    except Exception as e:
        print(f"❌ BlockingRequest Error: {str(e)}")
        import traceback
        traceback.print_exc()
    
    # Check 4: Verify alert service
    print("\n4. CHECKING ALERT SERVICE:")
    try:
        from apps.alerts.services import AlertService
        print("✅ AlertService imported successfully")
        
        # Test SMS function
        print(f"✅ _send_sms method exists: {hasattr(AlertService, '_send_sms')}")
        
    except Exception as e:
        print(f"❌ Alert Service Error: {str(e)}")
    
    # Check 5: Verify URL routing
    print("\n5. CHECKING URL ROUTING:")
    try:
        from django.urls import reverse
        try:
            url = reverse('api_blocking_request')
            print(f"✅ Blocking API URL: {url}")
        except Exception as url_error:
            print(f"❌ URL Error: {str(url_error)}")
    except Exception as e:
        print(f"❌ URL Check Error: {str(e)}")
    
    print("\n" + "=" * 50)
    print("🔧 COMMON ISSUES AND SOLUTIONS:")
    print("1. CSRF Token: Make sure form includes CSRF token")
    print("2. Authentication: Must be logged in as VRO")
    print("3. ULPID: Use exact ULPID from database")
    print("4. Required Fields: ulpid, blocking_reason, written_justification")
    print("5. File Uploads: Optional, but check if causing issues")
    
    print("\n📱 TESTING RECOMMENDATIONS:")
    print("1. Open browser dev tools (F12)")
    print("2. Go to Network tab")
    print("3. Submit blocking form")
    print("4. Check the failing request for details")
    print("5. Look at Response tab for error message")

if __name__ == '__main__':
    debug_blocking_submission()
