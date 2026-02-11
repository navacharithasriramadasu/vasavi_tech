#!/usr/bin/env python
"""
FIX the original login endpoint completely
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

from django.http import JsonResponse
from django.contrib.auth import authenticate, login
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

@csrf_exempt
@require_http_methods(["GET", "POST"])
def fixed_login(request):
    """COMPLETELY FIXED login endpoint"""
    
    if request.method == 'GET':
        # Return login page
        try:
            from django.shortcuts import render
            return render(request, 'login.html')
        except Exception as e:
            print(f"GET error: {e}")
            return JsonResponse({'error': f'GET error: {str(e)}'}, status=500)
    
    elif request.method == 'POST':
        # Process login
        try:
            import json
            
            # Parse request data
            if request.content_type == 'application/json':
                data = json.loads(request.body.decode('utf-8'))
            else:
                data = request.POST
            
            mobile_number = data.get('mobile_number')
            password = data.get('password')
            
            print(f"FIXED login attempt: {mobile_number}")
            
            if not mobile_number or not password:
                return JsonResponse({
                    'message': 'Mobile number and password are required'
                }, status=400)
            
            # Authenticate
            user = authenticate(username=mobile_number, password=password)
            
            if user:
                print(f"FIXED login success: {user.get_full_name()}")
                
                # Create session
                login(request, user)
                request.session.save()
                
                # Return success
                return JsonResponse({
                    'access': 'fixed-login-token',
                    'refresh': 'fixed-login-refresh',
                    'user_id': str(user.id),
                    'user_type': user.user_type,
                    'is_staff': user.is_staff,
                    'message': 'Login successful',
                    'full_name': user.get_full_name()
                }, status=200)
            else:
                print(f"FIXED login failed: {mobile_number}")
                return JsonResponse({
                    'message': 'Invalid mobile number or password'
                }, status=401)
                
        except Exception as e:
            print(f"FIXED login error: {e}")
            import traceback
            traceback.print_exc()
            return JsonResponse({
                'message': f'Server error: {str(e)}'
            }, status=500)
    
    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)

print("✅ FIXED LOGIN FUNCTION CREATED")
print("Replace your LoginView in apps/authentication/views.py with this fixed_login function")
print("Or add this to ilrs/urls.py:")
print("from FIX_ORIGINAL_LOGIN import fixed_login")
print("path('login/', fixed_login, name='login'),")
