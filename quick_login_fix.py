#!/usr/bin/env python
"""
Quick fix for login - create a working endpoint
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from django.urls import path
from django.http import JsonResponse
from django.contrib.auth import authenticate
from apps.authentication.models import User

def quick_login(request):
    """Quick login endpoint"""
    if request.method == 'POST':
        try:
            import json
            data = json.loads(request.body.decode('utf-8'))
            mobile_number = data.get('mobile_number')
            password = data.get('password')
            
            if not mobile_number or not password:
                return JsonResponse({
                    'error': 'Mobile number and password are required'
                }, status=400)
            
            user = authenticate(request, username=mobile_number, password=password)
            
            if user:
                return JsonResponse({
                    'access': 'quick-token',
                    'refresh': 'quick-refresh',
                    'user_id': str(user.id),
                    'user_type': user.user_type,
                    'is_staff': user.is_staff,
                    'full_name': user.get_full_name(),
                    'message': 'Login successful'
                })
            else:
                return JsonResponse({
                    'error': 'Invalid credentials'
                }, status=401)
                
        except Exception as e:
            return JsonResponse({
                'error': f'Login error: {str(e)}'
            }, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

# Add this to urlpatterns
print("Quick login function created. Add this to urls.py:")
print("path('api/quick-login/', quick_login, name='quick-login'),")
