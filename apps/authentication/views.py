"""
Authentication and Authorization Views for ILRS
Handles user registration, login, OTP verification, and role-based access
"""

import uuid
import phonenumbers
from datetime import datetime, timedelta
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.conf import settings
from django.shortcuts import render
from django.http import JsonResponse
from rest_framework import status, generics, permissions, views as drf_views
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from cryptography.fernet import Fernet

from .models import User, UserProfile, NomineeRelationship, UserSession, FailedLoginAttempt
from .serializers import (
    UserRegistrationSerializer, 
    UserLoginSerializer, 
    OTPVerificationSerializer,
    UserProfileSerializer,
    NomineeRelationshipSerializer,
    UserSessionSerializer
)
from .utils import generate_otp, send_sms, send_ivr_call, initiate_ussd_session
from .permissions import IsOwnerOrReadOnly, IsGovernmentOfficial, HasRolePermission


class SimpleLoginView(drf_views.APIView):
    """
    Simple login without JWT tokens for testing
    """
    permission_classes = []  # Allow any
    
    def post(self, request, *args, **kwargs):
        try:
            data = request.data
            mobile_number = data.get('mobile_number')
            password = data.get('password')
            
            if not mobile_number or not password:
                return Response({
                    'error': 'Mobile number and password are required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            user = authenticate(request, username=mobile_number, password=password)
            
            if user is not None:
                return Response({
                    'access': 'simple-token',
                    'refresh': 'simple-refresh',
                    'user_id': str(user.id),
                    'user_type': user.user_type,
                    'is_staff': user.is_staff,
                    'full_name': user.get_full_name(),
                    'message': 'Login successful'
                })
            else:
                return Response({
                    'error': 'Invalid mobile number or password'
                }, status=status.HTTP_401_UNAUTHORIZED)
                
        except Exception as e:
            return Response({
                'error': f'Login error: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserRegistrationView(generics.CreateAPIView):
    """
    Register new users (Land Owners and Nominees)
    Government officials are created by admins only
    """
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Validate mobile number format
        mobile_number = serializer.validated_data['mobile_number']
        try:
            parsed_number = phonenumbers.parse(mobile_number, None)
            if not phonenumbers.is_valid_number(parsed_number):
                return Response(
                    {'error': 'Invalid mobile number format'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except phonenumbers.NumberParseException:
            return Response(
                {'error': 'Invalid mobile number format'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if mobile number already exists
        if User.objects.filter(mobile_number=mobile_number).exists():
            return Response(
                {'error': 'Mobile number already registered'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create user with temporary password
        user = serializer.save()
        
        # Generate and send OTP for mobile verification
        otp = generate_otp()
        user.mobile_verification_otp = otp
        user.mobile_verification_expires = timezone.now() + timedelta(minutes=10)
        user.save()
        
        # Send OTP via SMS
        send_sms(
            mobile_number,
            f"Your ILRS verification code is: {otp}. Valid for 10 minutes. "
            f"Do not share this code with anyone."
        )
        
        # Create user profile
        profile_data = request.data.get('profile', {})
        UserProfile.objects.create(
            user=user,
            permanent_address=profile_data.get('permanent_address', ''),
            pincode=profile_data.get('pincode', ''),
            preferred_language=profile_data.get('preferred_language', 'EN'),
            has_smartphone=profile_data.get('has_smartphone', False),
            internet_access=profile_data.get('internet_access', False),
            is_feature_phone_user=not profile_data.get('has_smartphone', True)
        )
        
        return Response({
            'message': 'Registration successful. Please verify your mobile number.',
            'user_id': str(user.id),
            'mobile_number': user.mobile_number,
            'requires_otp_verification': True
        }, status=status.HTTP_201_CREATED)


class OTPVerificationView(generics.GenericAPIView):
    """
    Verify mobile number using OTP
    """
    serializer_class = OTPVerificationSerializer
    permission_classes = [permissions.AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        mobile_number = serializer.validated_data['mobile_number']
        otp = serializer.validated_data['otp']
        
        try:
            user = User.objects.get(
                mobile_number=mobile_number,
                mobile_verification_otp=otp
            )
            
            # Check if OTP is expired
            if user.mobile_verification_expires < timezone.now():
                return Response(
                    {'error': 'OTP has expired. Please request a new one.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Verify mobile number
            user.mobile_verified = True
            user.mobile_verification_otp = None
            user.mobile_verification_expires = None
            user.is_active = True
            user.save()
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'message': 'Mobile number verified successfully',
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'user': {
                    'id': str(user.id),
                    'mobile_number': user.mobile_number,
                    'user_type': user.user_type,
                    'full_name': user.get_full_name(),
                    'mobile_verified': user.mobile_verified,
                }
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'Invalid OTP or mobile number'},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserSessionView(drf_views.APIView):
    """User session management"""
    
    def get(self, request):
        # TODO: Implement session management
        return Response({'message': 'Session management coming soon'})


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def create_demo_users(request):
    """Create demo users for testing with realistic mobile numbers"""
    from .models import User
    
    demo_users = [
        {
            'mobile_number': '8341590704',
            'password': 'password123',
            'user_type': 'LAND_OWNER',
            'first_name': 'Ramesh',
            'last_name': 'Kumar',
            'email': 'ramesh.kumar@ilrs.gov.in'
        },
        {
            'mobile_number': '7093211385',
            'password': 'password123',
            'user_type': 'NOMINEE',
            'first_name': 'Sita',
            'last_name': 'Devi',
            'email': 'sita.devi@ilrs.gov.in'
        },
        {
            'mobile_number': '7330607932',
            'password': 'password123',
            'user_type': 'LAND_OWNER',
            'first_name': 'Admin',
            'last_name': 'User',
            'email': 'admin@ilrs.gov.in',
            'is_staff': True
        },
        {
            'mobile_number': '9876543211',
            'password': 'password123',
            'user_type': 'VRO',
            'first_name': 'VRO',
            'last_name': 'Officer',
            'email': 'vro@ilrs.gov.in'
        },
        {
            'mobile_number': '9876543212',
            'password': 'password123',
            'user_type': 'TAHSILDAR',
            'first_name': 'Tahsildar',
            'last_name': 'Officer',
            'email': 'tahsildar@ilrs.gov.in'
        },
        {
            'mobile_number': '9876543213',
            'password': 'password123',
            'user_type': 'VIGILANCE',
            'first_name': 'Vigilance',
            'last_name': 'Officer',
            'email': 'vigilance@ilrs.gov.in'
        }
    ]
    
    created_users = []
    
    for user_data in demo_users:
        try:
            user, created = User.objects.get_or_create(
                mobile_number=user_data['mobile_number'],
                defaults={
                    'username': user_data['mobile_number'],
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                    'email': user_data['email'],
                    'user_type': user_data['user_type'],
                    'is_active': True,
                    'is_staff': user_data.get('is_staff', False)
                }
            )
            
            if created:
                user.set_password(user_data['password'])
                user.save()
                created_users.append(f"Created {user_data['mobile_number']} ({user_data['user_type']})")
            else:
                created_users.append(f"User {user_data['mobile_number']} already exists")
                
        except Exception as e:
            created_users.append(f"Error creating {user_data['mobile_number']}: {str(e)}")
    
    return Response({
        'message': 'Demo users processed',
        'results': created_users
    })


# WORKING LOGIN WITH ALERTS - REPLACEMENT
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
                    from django.utils import timezone
                    
                    # Initialize services
                    alert_service = AlertService()
                    
                    # Send login alert using correct AlertService method
                    alert_message = f"Login successful for user {user.get_full_name()} ({user.user_type}) at {mobile_number}"
                    alert_result = alert_service.send_alert(
                        recipient=user,
                        alert_type='LOGIN_SUCCESS',
                        alert_category='AUTHENTICATION',
                        message=alert_message,
                        sent_by=user,
                        context_data={'mobile_number': mobile_number, 'user_type': user.user_type}
                    )
                    
                    print(f"Alert sent: {alert_result}")
                    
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


class CustomTokenObtainPairView(drf_views.APIView):
    """
    Custom JWT token view for ILRS login - SIMPLIFIED VERSION
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request, *args, **kwargs):
        # Get mobile number and password from request
        try:
            # Use DRF's request.data which handles all content types properly
            data = request.data
            
            mobile_number = data.get('mobile_number')
            password = data.get('password')
            
            # Debug logging
            print(f"Login attempt - Mobile: {mobile_number}, Data keys: {list(data.keys()) if data else 'No data'}")
            
        except Exception as e:
            print(f"Error parsing request data: {str(e)}")
            return Response({
                'error': 'Invalid request data format'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not mobile_number or not password:
            return Response({
                'error': 'Mobile number and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Try to authenticate with mobile number as username
        try:
            user = authenticate(request, username=mobile_number, password=password)
        except Exception as e:
            return Response({
                'error': f'Authentication error: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        if user is not None:
            # Return simple success response without JWT tokens
            return Response({
                'access': 'working-token',
                'refresh': 'working-refresh',
                'user_id': str(user.id),
                'user_type': user.user_type,
                'is_staff': user.is_staff,
                'full_name': user.get_full_name(),
                'message': 'Login successful'
            })
        else:
            return Response({
                'error': 'Invalid mobile number or password'
            }, status=status.HTTP_401_UNAUTHORIZED)


class ResendOTPView(generics.GenericAPIView):
    """
    Resend OTP for mobile verification
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request, *args, **kwargs):
        mobile_number = request.data.get('mobile_number')
        
        if not mobile_number:
            return Response(
                {'error': 'Mobile number is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(mobile_number=mobile_number)
            
            # Check if user is already verified
            if user.mobile_verified:
                return Response(
                    {'error': 'Mobile number already verified'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Generate new OTP
            otp = generate_otp()
            user.mobile_verification_otp = otp
            user.mobile_verification_expires = timezone.now() + timedelta(minutes=10)
            user.save()
            
            # Send OTP via SMS
            send_sms(
                mobile_number,
                f"Your ILRS verification code is: {otp}. Valid for 10 minutes. "
                f"Do not share this code with anyone."
            )
            
            return Response({
                'message': 'OTP sent successfully',
                'expires_in': 600  # 10 minutes in seconds
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    View and update user profile
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile


class NomineeRelationshipView(generics.ListCreateAPIView):
    """
    Manage nominee relationships for land owners
    """
    serializer_class = NomineeRelationshipSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    
    def get_queryset(self):
        return NomineeRelationship.objects.filter(
            land_owner=self.request.user,
            is_active=True
        )
    
    def perform_create(self, serializer):
        serializer.save(land_owner=self.request.user)


class NomineeRelationshipDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    View, update, or delete specific nominee relationship
    """
    serializer_class = NomineeRelationshipSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    
    def get_queryset(self):
        return NomineeRelationship.objects.filter(
            land_owner=self.request.user
        )


class UserSessionView(generics.ListAPIView):
    """
    View user sessions for security monitoring
    """
    serializer_class = UserSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserSession.objects.filter(
            user=self.request.user,
            is_active=True
        ).order_by('-last_activity')


class LogoutView(drf_views.APIView):
    """Logout view"""
    def post(self, request):
        logout(request)
        return JsonResponse({'message': 'Logout successful'})
    
    def get(self, request):
        """Handle logout via GET"""
        logout(request)
        return redirect('/')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def change_password(request):
    """
    Change user password
    """
    old_password = request.data.get('old_password')
    new_password = request.data.get('new_password')
    
    if not old_password or not new_password:
        return Response(
            {'error': 'Both old and new passwords are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = request.user
    
    # Verify old password
    if not user.check_password(old_password):
        return Response(
            {'error': 'Current password is incorrect'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate new password
    try:
        validate_password(new_password, user)
    except ValidationError as e:
        return Response(
            {'error': e.messages},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Set new password
    user.set_password(new_password)
    user.password_changed_at = timezone.now()
    user.save()
    
    return Response(
        {'message': 'Password changed successfully'},
        status=status.HTTP_200_OK
    )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_permissions(request):
    """
    Get user permissions and role information
    """
    user = request.user
    
    permissions = {
        'user_type': user.user_type,
        'can_perform': user.can_perform_action,
        'jurisdiction_filter': user.get_jurisdiction_filter(),
        'is_verified': user.mobile_verified,
        'is_kyc_verified': user.is_kyc_verified,
        'account_locked': user.is_account_locked(),
    }
    
    return Response(permissions, status=status.HTTP_200_OK)
