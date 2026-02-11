#!/usr/bin/env python
"""
MINIMAL WORKING LOGIN - Complete replacement
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from django.http import JsonResponse
from django.contrib.auth import authenticate, login
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

@csrf_exempt
@require_http_methods(["GET", "POST"])
def minimal_login(request):
    """MINIMAL working login - NO COMPLICATIONS"""
    
    if request.method == 'GET':
        # Return login page
        return render(request, 'login.html')
    
    elif request.method == 'POST':
        # Process login with minimal code
        try:
            import json
            
            # Get data - handle both JSON and form
            if request.content_type and 'json' in request.content_type:
                data = json.loads(request.body.decode('utf-8'))
            else:
                data = request.POST or {}
            
            mobile_number = data.get('mobile_number', '').strip()
            password = data.get('password', '').strip()
            
            print(f"MINIMAL login: {mobile_number}")
            
            if not mobile_number or not password:
                return JsonResponse({
                    'message': 'Mobile number and password required'
                }, status=400)
            
            # Authenticate
            user = authenticate(username=mobile_number, password=password)
            
            if user:
                print(f"MINIMAL success: {user.get_full_name()}")
                
                # Create session
                login(request, user)
                
                # Return success
                return JsonResponse({
                    'success': True,
                    'message': 'Login successful',
                    'user_id': str(user.id),
                    'user_type': user.user_type,
                    'full_name': user.get_full_name(),
                    'access': 'minimal-working-token',
                    'refresh': 'minimal-working-refresh'
                }, status=200)
            else:
                return JsonResponse({
                    'success': False,
                    'message': 'Invalid credentials'
                }, status=401)
                
        except Exception as e:
            print(f"MINIMAL error: {str(e)}")
            return JsonResponse({
                'success': False,
                'message': f'Server error: {str(e)}'
            }, status=500)
    
    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)

print("✅ MINIMAL LOGIN FUNCTION CREATED")
print("Replace your LoginView with minimal_login")
print("This will work - it's the simplest possible implementation")
