#!/usr/bin/env python
"""
Create a simple working login view
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from django.http import JsonResponse
from django.contrib.auth import authenticate
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

@csrf_exempt
@require_http_methods(["POST"])
def working_login(request):
    """Simple working login endpoint"""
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
                'access': 'working-token',
                'refresh': 'working-refresh',
                'user_id': str(user.id),
                'user_type': user.user_type,
                'is_staff': user.is_staff,
                'full_name': user.get_full_name(),
                'message': 'Login successful'
            })
        else:
            return JsonResponse({
                'error': 'Invalid mobile number or password'
            }, status=401)
            
    except Exception as e:
        return JsonResponse({
            'error': f'Login error: {str(e)}'
        }, status=500)

print("Add this to ilrs/urls.py:")
print("path('api/working-login/', working_login, name='working-login'),")
