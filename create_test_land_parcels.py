#!/usr/bin/env python
"""
Create test land parcels with realistic ULPID and mobile number mappings
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from apps.land_registry.models import LandParcel, SurveyNumber, Village, Taluk, RevenueDivision, District, State
from apps.authentication.models import User, NomineeRelationship

def create_test_land_parcels():
    """Create test land parcels with realistic ULPID mappings"""
    
    print("CREATING TEST LAND PARCELS")
    print("=" * 40)
    
    try:
        # Get or create test users
        owner = User.objects.filter(user_type='LAND_OWNER', mobile_number='8341590704').first()
        if not owner:
            owner = User.objects.create_user(
                username='8341590704',
                mobile_number='8341590704',
                password='password123',
                user_type='LAND_OWNER',
                first_name='Test',
                last_name='Owner'
            )
            print(f"Created owner: {owner.get_full_name()} ({owner.mobile_number})")
        
        nominee = User.objects.filter(user_type='NOMINEE', mobile_number='7093211385').first()
        if not nominee:
            nominee = User.objects.create_user(
                username='7093211385',
                mobile_number='7093211385',
                password='password123',
                user_type='NOMINEE',
                first_name='Test',
                last_name='Nominee'
            )
            print(f"Created nominee: {nominee.get_full_name()} ({nominee.mobile_number})")
        
        # Create geographical hierarchy (simplified)
        state, created = State.objects.get_or_create(
            name='Telangana',
            defaults={'code': 'TS'}
        )
        
        district, created = District.objects.get_or_create(
            state=state,
            name='Ranga Reddy',
            defaults={'code': 'RR'}
        )
        
        revenue_division, created = RevenueDivision.objects.get_or_create(
            district=district,
            name='Ranga Reddy Revenue Division',
            defaults={'code': 'RRD'}
        )
        
        mandal, created = Taluk.objects.get_or_create(
            revenue_division=revenue_division,
            name='Chevella',
            defaults={'code': 'CHV'}
        )
        
        village, created = Village.objects.get_or_create(
            taluk=mandal,
            name='Mankal',
            defaults={'pincode': '501501'}
        )
        
        # Create survey number
        survey_number, created = SurveyNumber.objects.get_or_create(
            village=village,
            survey_number='001',
            defaults={
                'subdivision': 'A',
                'total_area': 10000.00,
                'land_classification': 'AGRICULTURAL'
            }
        )
        
        # Create test land parcels with realistic ULPIDs
        test_parcels = [
            {
                'ulpid': 'TS-2023-RR-CHV-001-001',
                'parcel_number': '001',
                'area': 2500.00,
                'description': 'Test Land 1 - Owner gets SMS alerts'
            },
            {
                'ulpid': 'TS-2023-RR-CHV-001-002', 
                'parcel_number': '002',
                'area': 3000.00,
                'description': 'Test Land 2 - Owner and Nominee get SMS alerts'
            },
            {
                'ulpid': 'TS-2023-RR-CHV-002-001',
                'parcel_number': '001', 
                'area': 2000.00,
                'description': 'Test Land 3 - Owner gets SMS alerts'
            }
        ]
        
        created_parcels = []
        
        for parcel_data in test_parcels:
            land_parcel, created = LandParcel.objects.get_or_create(
                ulpid=parcel_data['ulpid'],
                defaults={
                    'survey_number': survey_number,
                    'parcel_number': parcel_data['parcel_number'],
                    'current_owner': owner,
                    'area': parcel_data['area'],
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
                print(f"   Area: {land_parcel.area} sq meters")
                created_parcels.append(land_parcel)
                
                # Create nominee relationship for second parcel
                if parcel_data['ulpid'] == 'TS-2023-RR-CHV-001-002':
                    nominee_rel, created = NomineeRelationship.objects.get_or_create(
                        land_owner=land_parcel.current_owner,
                        nominee=nominee,
                        defaults={
                            'relationship_type': 'FAMILY',
                            'is_active': True,
                            'can_consent_mutations': True,
                            'can_initiate_actions': False,
                            'can_view_records': True
                        }
                    )
                    if created:
                        print(f"   Nominee: {nominee_rel.nominee.get_full_name()} ({nominee_rel.nominee.mobile_number})")
            else:
                print(f"Land parcel already exists: {land_parcel.ulpid}")
                print(f"   Owner: {land_parcel.current_owner.get_full_name()} ({land_parcel.current_owner.mobile_number})")
        
        print(f"\n✅ Created {len(created_parcels)} test land parcels")
        
        # Show final mappings
        print(f"\nFINAL ULPID MAPPINGS FOR SMS ALERTS:")
        print("=" * 50)
        
        all_parcels = LandParcel.objects.all()
        for parcel in all_parcels:
            print(f"ULPID: {parcel.ulpid}")
            print(f"   Owner SMS: {parcel.current_owner.mobile_number}")
            
            # Check nominee
            nominee_rel = NomineeRelationship.objects.filter(land_owner=parcel.current_owner).first()
            if nominee_rel:
                print(f"   Nominee SMS: {nominee_rel.nominee.mobile_number}")
            else:
                print(f"   Nominee SMS: None")
            print()
        
        print("📱 SMS ALERT TESTING:")
        print("Use these ULPIDs in VRO dashboard to test blocking alerts:")
        for parcel in all_parcels:
            print(f"   {parcel.ulpid}")
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    create_test_land_parcels()
