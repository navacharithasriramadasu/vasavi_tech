"""
Signals for Authentication app
"""

from django.db.models.signals import post_save, pre_save, post_delete
from django.dispatch import receiver
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.utils import timezone
from .models import User, UserProfile, UserSession, FailedLoginAttempt
from .utils import get_location_from_ip, calculate_risk_score


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Create UserProfile when User is created
    """
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """
    Save UserProfile when User is saved
    """
    if hasattr(instance, 'profile'):
        instance.profile.save()


@receiver(pre_save, sender=User)
def user_pre_save(sender, instance, **kwargs):
    """
    Handle user pre-save operations
    """
    # Set username as mobile number if not set
    if not instance.username:
        instance.username = instance.mobile_number


@receiver(user_logged_in)
def user_logged_in_handler(sender, request, user, **kwargs):
    """
    Handle successful user login
    """
    # Get client information
    ip_address = get_client_ip(request)
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    # Get location information
    location = get_location_from_ip(ip_address) or {}
    
    # Update user's last login IP
    user.last_login_ip = ip_address
    user.save(update_fields=['last_login_ip'])
    
    # Create or update session
    session_key = request.session.session_key
    if session_key:
        UserSession.objects.update_or_create(
            session_key=session_key,
            defaults={
                'user': user,
                'ip_address': ip_address,
                'user_agent': user_agent,
                'device_type': detect_device_type(user_agent),
                'country': location.get('country'),
                'state': location.get('state'),
                'city': location.get('city'),
                'is_active': True,
                'last_activity': timezone.now(),
                'risk_score': calculate_risk_score(user, 'login', {
                    'unusual_location': is_unusual_location(user, location),
                    'unusual_device': is_unusual_device(user, user_agent)
                })
            }
        )


@receiver(user_logged_out)
def user_logged_out_handler(sender, request, user, **kwargs):
    """
    Handle user logout
    """
    session_key = request.session.session_key
    if session_key:
        UserSession.objects.filter(
            session_key=session_key,
            user=user
        ).update(
            is_active=False,
            logout_time=timezone.now()
        )


@receiver(user_login_failed)
def user_login_failed_handler(sender, credentials, request, **kwargs):
    """
    Handle failed login attempts
    """
    username = credentials.get('username', '')
    ip_address = get_client_ip(request)
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    # Get location information
    location = get_location_from_ip(ip_address) or {}
    
    # Create failed login attempt record
    FailedLoginAttempt.objects.create(
        username=username,
        ip_address=ip_address,
        user_agent=user_agent,
        failure_reason='INVALID_CREDENTIALS',
        country=location.get('country'),
        state=location.get('state')
    )
    
    # Update user's failed login attempts if user exists
    try:
        user = User.objects.get(username=username)
        user.failed_login_attempts += 1
        
        # Lock account after 5 failed attempts
        if user.failed_login_attempts >= 5:
            user.account_locked_until = timezone.now() + timezone.timedelta(minutes=30)
        
        user.save(update_fields=['failed_login_attempts', 'account_locked_until'])
    except User.DoesNotExist:
        pass


@receiver(post_delete, sender=UserSession)
def user_session_deleted(sender, instance, **kwargs):
    """
    Handle user session deletion
    """
    # Log session deletion for audit purposes
    pass


def get_client_ip(request):
    """
    Get client IP address from request
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def detect_device_type(user_agent):
    """
    Detect device type from user agent
    """
    user_agent = user_agent.lower()
    
    if any(keyword in user_agent for keyword in ['nokia', 'samsung', 'feature phone']):
        return 'FEATURE_PHONE'
    elif any(keyword in user_agent for keyword in ['mobile', 'android', 'iphone']):
        return 'MOBILE'
    elif any(keyword in user_agent for keyword in ['tablet', 'ipad']):
        return 'TABLET'
    else:
        return 'DESKTOP'


def is_unusual_location(user, location):
    """
    Check if login location is unusual for the user
    """
    if not location:
        return False
    
    # Get user's previous sessions
    previous_sessions = UserSession.objects.filter(
        user=user,
        is_active=True
    ).exclude(
        ip_address__isnull=True
    )
    
    if not previous_sessions.exists():
        return False  # First login
    
    # Check if this is a new state/country
    previous_states = set(
        session.state for session in previous_sessions 
        if session.state
    )
    previous_countries = set(
        session.country for session in previous_sessions 
        if session.country
    )
    
    current_state = location.get('state')
    current_country = location.get('country')
    
    unusual = False
    if current_state and current_state not in previous_states:
        unusual = True
    if current_country and current_country not in previous_countries:
        unusual = True
    
    return unusual


def is_unusual_device(user, user_agent):
    """
    Check if login device is unusual for the user
    """
    # Get user's previous sessions
    previous_sessions = UserSession.objects.filter(
        user=user,
        is_active=True
    ).exclude(
        user_agent__isnull=True
    )
    
    if not previous_sessions.exists():
        return False  # First login
    
    # Check device type
    current_device_type = detect_device_type(user_agent)
    previous_device_types = set(
        session.device_type for session in previous_sessions 
        if session.device_type
    )
    
    return current_device_type not in previous_device_types
