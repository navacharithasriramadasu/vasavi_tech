#!/usr/bin/env python
"""
Check ULPID mappings to owner and nominee mobile numbers
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from apps.land_registry.models import LandParcel
from apps.authentication.models import User

def check_ulpid_mappings():
    """Check all land parcels and their owner/nominee mappings"""
    
    print("🗺️  ULPID MAPPINGS TO MOBILE NUMBERS")
    print("=" * 60)
    
    try:
        # Get all land parcels
        land_parcels = LandParcel.objects.all()
        
        if not land_parcels.exists():
            print("❌ No land parcels found in database")
            print("\n📝 To create test land parcels:")
            print("1. Make sure you have LAND_OWNER and NOMINEE users")
            print("2. Create land parcels with ULPID and owner assignments")
            return
        
        print(f"Found {land_parcels.count()} land parcels:\n")
        
        for parcel in land_parcels:
            print(f"📍 ULPID: {parcel.ulpid}")
            print(f"   Owner: {parcel.current_owner.get_full_name()} ({parcel.current_owner.mobile_number})")
            
            # Check for nominee relationships
            try:
                from apps.authentication.models import NomineeRelationship
                nominee_relationships = NomineeRelationship.objects.filter(land_parcel=parcel)
                
                if nominee_relationships.exists():
                    for rel in nominee_relationships:
                        print(f"   Nominee: {rel.nominee.get_full_name()} ({rel.nominee.mobile_number})")
                else:
                    print(f"   Nominee: None")
            except:
                print(f"   Nominee: None (NomineeRelationship model not available)")
            
            print(f"   Status: {'Blocked' if parcel.is_blocked else 'Active'}")
            print(f"   Area: {parcel.area} sq meters")
            print("-" * 40)
        
        # Show available users for creating test parcels
        print(f"\n👥 Available Users:")
        owners = User.objects.filter(user_type='LAND_OWNER')
        nominees = User.objects.filter(user_type='NOMINEE')
        
        print(f"\n🏠 Land Owners ({owners.count()}):")
        for owner in owners:
            print(f"   {owner.get_full_name()} - {owner.mobile_number}")
        
        print(f"\n📋 Nominees ({nominees.count()}):")
        for nominee in nominees:
            print(f"   {nominee.get_full_name()} - {nominee.mobile_number}")
        
        # Show realistic test ULPIDs that can be used
        print(f"\n📝 SUGGESTED TEST ULPIDs:")
        print("   TS-2023-001-001-001 (Test Land 1)")
        print("   TS-2023-001-001-002 (Test Land 2)")
        print("   TS-2023-001-002-001 (Test Land 3)")
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    check_ulpid_mappings()
