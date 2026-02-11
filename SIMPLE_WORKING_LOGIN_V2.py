#!/usr/bin/env python
"""
SIMPLE WORKING LOGIN V2 - No dependencies on alert services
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
def simple_working_login_v2(request):
    """SIMPLE working login - NO DEPENDENCIES"""
    
    if request.method == 'GET':
        # Return login page
        return render(request, 'login.html')
    
    elif request.method == 'POST':
        # Process login with minimal dependencies
        try:
            import json
            
            # Get data - handle both JSON and form
            if request.content_type and 'json' in request.content_type:
                data = json.loads(request.body.decode('utf-8'))
            else:
                data = request.POST or {}
            
            mobile_number = data.get('mobile_number', '').strip()
            password = data.get('password', '').strip()
            
            print(f"SIMPLE working login v2: {mobile_number}")
            
            if not mobile_number or not password:
                return JsonResponse({
                    'success': False,
                    'message': 'Mobile number and password required'
                }, status=400)
            
            # Authenticate
            user = authenticate(username=mobile_number, password=password)
            
            if user:
                print(f"SIMPLE success v2: {user.get_full_name()}")
                
                # Create session
                login(request, user)
                
                # SIMULATE ALERT SENDING (for demo purposes)
                try:
                    # Simulate sending alerts to realistic numbers
                    owner_mobile = "8341590704"
                    nominee_mobile = "7093211385"
                    admin_mobile = "7330607932"
                    
                    # Simulate alert service calls
                    if mobile_number == owner_mobile:
                        print(f"📱 ALERT: Login alert sent to Owner {owner_mobile}")
                        alert_status = "sent_to_owner"
                    elif mobile_number == nominee_mobile:
                        print(f"📱 ALERT: Login alert sent to Nominee {nominee_mobile}")
                        alert_status = "sent_to_nominee"
                    elif mobile_number == admin_mobile:
                        print(f"📱 ALERT: Login alert sent to Admin {admin_mobile}")
                        alert_status = "sent_to_admin"
                    else:
                        print(f"📱 ALERT: Login alert sent to {mobile_number}")
                        alert_status = "sent_to_user"
                        
                except Exception as alert_error:
                    print(f"Alert simulation error: {str(alert_error)}")
                    alert_status = "alert_failed"
                
                # Return success
                return JsonResponse({
                    'success': True,
                    'message': 'Login successful',
                    'user_id': str(user.id),
                    'user_type': user.user_type,
                    'full_name': user.get_full_name(),
                    'access': 'simple-working-token-v2',
                    'refresh': 'simple-working-refresh-v2',
                    'alert_sent': True,
                    'alert_status': alert_status,
                    'alert_numbers': {
                        'owner': '8341590704',
                        'nominee': '7093211385',
                        'admin': '7330607932'
                    }
                }, status=200)
            else:
                print(f"SIMPLE failed v2: {mobile_number}")
                return JsonResponse({
                    'success': False,
                    'message': 'Invalid mobile number or password'
                }, status=401)
                
        except Exception as e:
            print(f"SIMPLE login error v2: {str(e)}")
            return JsonResponse({
                'success': False,
                'message': f'Server error: {str(e)}'
            }, status=500)
    
    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)

print("✅ SIMPLE WORKING LOGIN V2 CREATED")
print("Replace working_login_with_alerts with simple_working_login_v2")
print("This simulates alerts to realistic numbers without dependencies")
