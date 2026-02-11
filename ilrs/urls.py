"""
URL configuration for Intelligent Land Registry System (ILRS)
"""

from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.conf.urls.static import static

from apps.workflows.role_views import (
    guest_interface,
    owner_interface,
    nominee_interface,
    vro_interface,
    tahsildar_interface,
    rdo_interface,
    vigilance_interface,
    admin_interface,
    logout_view,
)
from apps.authentication.views import working_login_with_alerts

@csrf_exempt
@require_http_methods(["GET", "POST"])
def fixed_login(request):
    """COMPLETELY FIXED login endpoint"""
    
    if request.method == 'GET':
        # Return login page
        try:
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
            from django.contrib.auth import authenticate, login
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

@require_http_methods(["GET"])
def health_check(request):
    """Health check endpoint for load balancers and monitoring"""
    return JsonResponse({
        'status': 'healthy',
        'system': 'ILRS',
        'version': '1.0.0',
        'environment': 'production' if not settings.DEBUG else 'development'
    })

def home_view(request):
    """Home page view"""
    return render(request, 'ilrs_dashboard.html', {
        'title': 'Intelligent Land Registry System',
        'message': 'Welcome to ILRS - Government Land Record Management System'
    })

urlpatterns = [
    # Primary login endpoint used by the login page (JSON API)
    path("login/", working_login_with_alerts, name="login"),

    # Secondary login path for compatibility (can be used by admin/legacy links)
    path("accounts/login/", fixed_login, name="account_login"),

    # Role-based interfaces
    path("", guest_interface, name="guest_interface"),
    path("owner/", owner_interface, name="owner_interface"),
    path("nominee/", nominee_interface, name="nominee_interface"),
    path("vro/", vro_interface, name="vro_interface"),
    path("tahsildar/", tahsildar_interface, name="tahsildar_interface"),
    path("rdo/", rdo_interface, name="rdo_interface"),
    path("vigilance/", vigilance_interface, name="vigilance_interface"),
    path("admin-panel/", admin_interface, name="admin_interface"),
    path("logout/", logout_view, name="logout"),

    # Admin panel
    path("admin/", admin.site.urls),

    # API endpoints
    path("api/auth/", include("apps.authentication.urls")),
    path("api/land/", include("apps.land_registry.urls")),
    path("api/workflows/", include("apps.workflows.urls")),
    path("api/alerts/", include("apps.alerts.urls")),
    path("api/ai/", include("apps.ai_engine.urls")),
    path("api/audit/", include("apps.audit.urls")),

    # Health check
    path("health/", health_check, name="health_check"),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Custom admin site configuration
admin.site.site_header = 'Intelligent Land Registry System'
admin.site.site_title = 'ILRS Admin'
admin.site.index_title = 'Government Land Records Administration'
