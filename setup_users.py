#!/usr/bin/env python
"""
Setup realistic test users for ILRS
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from apps.authentication.models import User

def setup_realistic_users():
    """Create/update realistic test users"""
    
    users_data = [
        ('8341590704', 'LAND_OWNER', 'Owner'),
        ('7093211385', 'NOMINEE', 'Nominee'),
        ('7330607932', 'ADMIN', 'Admin Testing'),
    ]
    
    for mobile, user_type, first_name in users_data:
        user, created = User.objects.update_or_create(
            mobile_number=mobile,
            defaults={
                'username': mobile,
                'first_name': first_name,
                'email': f'{mobile}@test.com',
                'user_type': user_type,
                'is_active': True,
                'is_staff': user_type == 'ADMIN'
            }
        )
        user.set_password('password123')
        user.save()
        action = 'Created' if created else 'Updated'
        print(f'{action} user: {mobile} ({user_type})')
    
    print('\nRealistic users setup complete!')
    print('\nLogin Credentials:')
    print('Owner (Primary): 8341590704 / password123')
    print('Nominee: 7093211385 / password123')
    print('Admin Testing: 7330607932 / password123')
    print('VRO: 9876543211 / password123')
    print('Tahsildar: 9876543212 / password123')
    print('Vigilance: 9876543213 / password123')

if __name__ == '__main__':
    setup_realistic_users()
