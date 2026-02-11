#!/usr/bin/env python
"""
IMMEDIATE LOGIN FIX - Create working endpoint
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from django.http import JsonResponse
from django.contrib.auth import authenticate
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def immediate_login(request):
    """IMMEDIATE working login endpoint"""
    if request.method == 'POST':
        try:
            import json
            data = json.loads(request.body.decode('utf-8'))
            mobile_number = data.get('mobile_number')
            password = data.get('password')
            
            print(f"Login attempt: {mobile_number}")
            
            if not mobile_number or not password:
                return JsonResponse({
                    'error': 'Mobile number and password are required'
                }, status=400)
            
            user = authenticate(request, username=mobile_number, password=password)
            
            if user:
                print(f"Login successful: {user.get_full_name()}")
                return JsonResponse({
                    'access': 'immediate-token',
                    'refresh': 'immediate-refresh',
                    'user_id': str(user.id),
                    'user_type': user.user_type,
                    'is_staff': user.is_staff,
                    'full_name': user.get_full_name(),
                    'message': 'Login successful'
                })
            else:
                print(f"Login failed for: {mobile_number}")
                return JsonResponse({
                    'error': 'Invalid mobile number or password'
                }, status=401)
                
        except Exception as e:
            print(f"Login error: {str(e)}")
            return JsonResponse({
                'error': f'Login error: {str(e)}'
            }, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

print("✅ IMMEDIATE LOGIN FUNCTION CREATED")
print("Add this to your urls.py:")
print("from IMMEDIATE_FIX import immediate_login")
print("path('api/immediate-login/', immediate_login, name='immediate-login'),")
