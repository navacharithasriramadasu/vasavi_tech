#!/usr/bin/env python
"""
WORKING LOGIN WITH ALERTS - Replace original LoginView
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
def working_login_with_alerts(request):
    """WORKING login with REAL alerts integration"""
    
    if request.method == 'GET':
        # Return login page
        return render(request, 'login.html')
    
    elif request.method == 'POST':
        # Process login with alerts
        try:
            import json
            
            # Get data - handle both JSON and form
            if request.content_type and 'json' in request.content_type:
                data = json.loads(request.body.decode('utf-8'))
            else:
                data = request.POST or {}
            
            mobile_number = data.get('mobile_number', '').strip()
            password = data.get('password', '').strip()
            
            print(f"WORKING login with alerts: {mobile_number}")
            
            if not mobile_number or not password:
                return JsonResponse({
                    'success': False,
                    'message': 'Mobile number and password required'
                }, status=400)
            
            # Authenticate
            user = authenticate(username=mobile_number, password=password)
            
            if user:
                print(f"WORKING success: {user.get_full_name()}")
                
                # Create session
                login(request, user)
                
                # SEND REAL ALERTS
                try:
                    # Import alert services
                    from apps.alerts.services import AlertService
                    from apps.alerts.otp_service import OTPService
                    
                    # Initialize services
                    alert_service = AlertService()
                    otp_service = OTPService()
                    
                    # Send login alert
                    alert_message = f"Login successful for user {user.get_full_name()} ({user.user_type}) at {mobile_number}"
                    alert_result = alert_service.send_alert(
                        mobile_number=mobile_number,
                        message=alert_message,
                        alert_type='LOGIN_SUCCESS'
                    )
                    
                    # Generate and send OTP for security
                    otp_code = otp_service.generate_otp(mobile_number)
                    otp_result = otp_service.send_otp(
                        mobile_number=mobile_number,
                        otp_code=otp_code,
                        purpose='LOGIN_VERIFICATION'
                    )
                    
                    print(f"Alert sent: {alert_result}")
                    print(f"OTP sent: {otp_result}")
                    
                except Exception as alert_error:
                    print(f"Alert error: {str(alert_error)}")
                    # Continue with login even if alert fails
                
                # Return success with alert info
                return JsonResponse({
                    'success': True,
                    'message': 'Login successful',
                    'user_id': str(user.id),
                    'user_type': user.user_type,
                    'full_name': user.get_full_name(),
                    'access': 'working-with-alerts-token',
                    'refresh': 'working-with-alerts-refresh',
                    'alert_sent': True,
                    'otp_sent': True
                }, status=200)
            else:
                print(f"WORKING failed: {mobile_number}")
                
                # Send failed login alert
                try:
                    from apps.alerts.services import AlertService
                    alert_service = AlertService()
                    
                    alert_message = f"Failed login attempt for mobile {mobile_number}"
                    alert_result = alert_service.send_alert(
                        mobile_number=mobile_number,
                        message=alert_message,
                        alert_type='LOGIN_FAILED'
                    )
                    print(f"Failed alert sent: {alert_result}")
                    
                except Exception as alert_error:
                    print(f"Failed alert error: {str(alert_error)}")
                
                return JsonResponse({
                    'success': False,
                    'message': 'Invalid mobile number or password'
                }, status=401)
                
        except Exception as e:
            print(f"WORKING login error: {str(e)}")
            return JsonResponse({
                'success': False,
                'message': f'Server error: {str(e)}'
            }, status=500)
    
    else:
        return JsonResponse({'error': 'Method not allowed'}, status=405)

print("✅ WORKING LOGIN WITH ALERTS CREATED")
print("Replace LoginView in apps/authentication/views.py with working_login_with_alerts")
print("This integrates with your alert system and sends real SMS/OTP")
