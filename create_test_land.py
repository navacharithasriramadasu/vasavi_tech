#!/usr/bin/env python
"""
Create test land parcel for blocking alert testing
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from apps.land_registry.models import LandParcel
from apps.authentication.models import User

def create_test_land():
    """Create test land parcel with owner and nominee"""
    
    print("CREATING TEST LAND PARCEL")
    print("=" * 40)
    
    try:
        # Get test users
        owner = User.objects.filter(user_type='LAND_OWNER').first()
        nominee = User.objects.filter(user_type='NOMINEE').first()
        
        if not owner:
            print("No LAND_OWNER found. Creating one...")
            owner = User.objects.create_user(
                username='8341590704',
                mobile_number='8341590704',
                password='password123',
                user_type='LAND_OWNER',
                first_name='Test',
                last_name='Owner'
            )
            print(f"Created owner: {owner.get_full_name()} ({owner.mobile_number})")
        
        if not nominee:
            print("No NOMINEE found. Creating one...")
            nominee = User.objects.create_user(
                username='7093211385',
                mobile_number='7093211385',
                password='password123',
                user_type='NOMINEE',
                first_name='Test',
                last_name='Nominee'
            )
            print(f"Created nominee: {nominee.get_full_name()} ({nominee.mobile_number})")
        
        # Create test land parcel
        land_parcel, created = LandParcel.objects.get_or_create(
            ulpid='TEST-001',
            defaults={
                'current_owner': owner,
                'area': 2500.00,  # in square meters
                'parcel_number': '001',
                'ownership_type': 'INDIVIDUAL',
                'is_active': True,
                'is_blocked': False,
                'is_digitized': False,
                'is_verified': False
            }
        )
        
        if created:
            print(f"Created land parcel: {land_parcel.ulpid}")
            print(f"   Owner: {land_parcel.current_owner.get_full_name()} ({land_parcel.current_owner.mobile_number})")
        else:
            print(f"Land parcel already exists: {land_parcel.ulpid}")
            print(f"   Owner: {land_parcel.current_owner.get_full_name()} ({land_parcel.current_owner.mobile_number})")
        
        return land_parcel
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    land_parcel = create_test_land()
    if land_parcel:
        print("\nTest land parcel ready for blocking alert testing!")
        print("Now run: python test_blocking_alerts_simple.py")
