"""
Signals for Audit app
"""

# Register signals for Django model changes
from django.db.models.signals import pre_save, post_save, pre_delete, post_delete
from django.dispatch import receiver
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed

# Import models after avoiding circular imports
from django.contrib.auth import get_user_model
from .utils import (
    generate_log_id, get_client_ip, get_user_agent_info,
    calculate_risk_score, determine_security_flags, format_audit_message,
    create_correlation_id
)

User = get_user_model()


@receiver(user_logged_in)
def user_logged_in_handler(sender, request, **kwargs):
    """
    Log successful user login
    """
    user = sender
    ip_address = get_client_ip(request)
    user_agent_info = get_user_agent_info(request)
    
    try:
        # Calculate risk score
        context = {
            'new_user': user.date_joined and (timezone.now() - user.date_joined).days < 7,
            'unusual_location': False,  # Would need geolocation check
            'unusual_time': False,  # Would need time-based analysis
            'suspicious_patterns': False,
        }
        
        risk_score = calculate_risk_score('LOGIN_SUCCESS', user.user_type, context=context)
        security_flags = determine_security_flags('LOGIN_SUCCESS', user.user_type, context=context)
        
        # Create audit log
        AuditLogManager.log_action(
            user=user,
            action_type='LOGIN_SUCCESS',
            action_category='AUTHENTICATION',
            action_details={
                'login_method': kwargs.get('backend', 'unknown'),
                'session_id': request.session.session_key,
                'success': True
            },
            resource_type='USER_SESSION',
            resource_id=str(user.id),
            ip_address=ip_address,
            user_agent=user_agent_info,
            risk_score=risk_score,
            security_flags=security_flags,
            log_level='INFO'
        )
        
    except Exception as e:
        print(f"Error logging user login: {e}")


@receiver(user_logged_out)
def user_logged_out_handler(sender, request, **kwargs):
    """
    Log user logout
    """
    user = sender
    ip_address = get_client_ip(request)
    user_agent_info = get_user_agent_info(request)
    
    try:
        AuditLogManager.log_action(
            user=user,
            action_type='LOGOUT',
            action_category='AUTHENTICATION',
            action_details={
                'session_id': request.session.session_key,
                'success': True
            },
            resource_type='USER_SESSION',
            resource_id=str(user.id),
            ip_address=ip_address,
            user_agent=user_agent_info,
            log_level='INFO'
        )
        
    except Exception as e:
        print(f"Error logging user logout: {e}")


@receiver(user_login_failed)
def user_login_failed_handler(sender, credentials, request, **kwargs):
    """
    Log failed login attempt
    """
    ip_address = get_client_ip(request)
    user_agent_info = get_user_agent_info(request)
    
    # Get username from credentials
    username = credentials.get('username', 'unknown')
    
    try:
        # Calculate risk score
        context = {
            'multiple_failed_attempts': True,
            'suspicious_patterns': True,
            'brute_force_attack': True,
        }
        
        risk_score = calculate_risk_score('LOGIN_FAILED', 'LAND_OWNER', context=context)
        security_flags = determine_security_flags('LOGIN_FAILED', 'LAND_OWNER', context=context)
        
        # Create audit log
        AuditLogManager.log_action(
            user=None,  # Failed login may not have user object
            action_type='LOGIN_FAILED',
            action_category='AUTHENTICATION',
            action_details={
                'username': username,
                'error': kwargs.get('exception', 'Unknown error'),
                'session_id': request.session.session_key,
                'success': False
            },
            resource_type='USER_SESSION',
            resource_id=None,
            ip_address=ip_address,
            user_agent=user_agent_info,
            risk_score=risk_score,
            security_flags=security_flags,
            log_level='WARNING'
        )
        
    except Exception as e:
        print(f"Error logging failed login: {e}")


@receiver(post_save, sender=User)
def user_post_save(sender, instance, created, **kwargs):
    """
    Log user profile changes
    """
    if not created:
        return
    
    ip_address = None  # Would need to get from middleware
    
    try:
        # Check if this is a sensitive field change
        sensitive_fields = ['password', 'is_staff', 'is_superuser', 'user_permissions',
                          'is_active', 'date_joined', 'last_login']
        
        changed_fields = []
        for field in instance._meta.fields:
            if hasattr(instance, field) and field in sensitive_fields:
                old_value = getattr(instance._meta.model, field)
                new_value = getattr(instance, field)
                if old_value != new_value:
                    changed_fields.append(field)
        
        if changed_fields:
            context = {
                'sensitive_field_change': len(changed_fields) > 0,
                'privilege_escalation': 'is_staff' in changed_fields or 'is_superuser' in changed_fields,
            'user_type': instance.user_type,
            'previous_values': {field: str(getattr(instance._meta.model, field)) for field in changed_fields},
                'new_values': {field: str(getattr(instance, field)) for field in changed_fields},
            }
            
            risk_score = calculate_risk_score('PROFILE_UPDATE', instance.user_type, context=context)
            security_flags = determine_security_flags('PROFILE_UPDATE', instance.user_type, context=context)
            
            # Create audit log
            AuditLogManager.log_action(
                user=instance,
                action_type='PROFILE_UPDATE',
                action_category='USER_MANAGEMENT',
                action_details={
                    'changed_fields': changed_fields,
                    'context': context,
                'previous_values': context['previous_values'],
                    'new_values': context['new_values'],
                'session_id': None,
                    'success': True,
                },
                resource_type='USER_PROFILE',
                resource_id=str(instance.id),
                ip_address=ip_address,
                user_agent=get_user_agent_info(None),
                risk_score=risk_score,
                security_flags=security_flags,
                log_level='INFO'
            )
        
    except Exception as e:
        print(f"Error logging user profile change: {e}")


@receiver(pre_save)
def log_model_change(sender, instance, **kwargs):
    """Log changes to any Django model"""
    if hasattr(instance, '_meta'):
        # Skip if this is an audit log itself to avoid infinite loops
        if sender.__name__ == 'AuditLog':
            return

# Import AuditLog class for signal registration
try:
    from .models import AuditLog
    
    # Register audit log immutability
    @receiver(pre_save, sender=AuditLog)
    def audit_log_pre_save(sender, instance, **kwargs):
        """
        Ensure audit log immutability
        """
        if instance.pk and not instance.is_immutable:
            raise ValueError("Audit logs are immutable and cannot be modified")
            
except ImportError:
    # If AuditLog is not available (MongoDB not available), skip registration
    pass

# Custom middleware to capture request information
class AuditMiddleware:
    """
    Middleware to capture request information for audit logging
    """
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Store request information for later use
        request._audit_info = {
            'ip_address': get_client_ip(request),
            'user_agent': get_user_agent_info(request),
            'method': request.method,
            'path': request.path,
            'content_type': request.content_type,
            'session_id': request.session.session_key if hasattr(request, 'session') and request.session else None,
            'user': getattr(request, 'user', None),
            'timestamp': timezone.now(),
            'start_time': timezone.now(),
        }
        
        response = self.get_response(request)
        
        # Process response
        response = self.get_response(request)
        
        # Log request completion
        if hasattr(response, 'status_code') and response.status_code == 200:
            request._audit_info['end_time'] = timezone.now()
            request._audit_info['execution_time_ms'] = (
                (request._audit_info['end_time'] - request._audit_info['start_time']).total_seconds() * 1000
            )
            
            # Log successful request
            if hasattr(request, 'user') and request.user.is_authenticated:
                AuditLogManager.log_action(
                    user=request.user,
                    action_type='API_ACCESS',
                    action_category='API_ACCESS',
                    action_details={
                        'endpoint': request.path,
                        'method': request.method,
                        'query_params': dict(request.GET.dict()),
                    },
                    ip_address=request._audit_info['ip_address'],
                    user_agent=request._audit_info['user_agent'],
                    risk_score=calculate_risk_score('API_ACCESS', request.user.user_type if hasattr(request, 'user') else 'ANONYMOUS'),
                    context={
                        'unusual_time': False,
                        'high_frequency': False,
                        'suspicious_patterns': False,
                    },
                    security_flags=determine_security_flags('API_ACCESS', request.user.user_type if hasattr(request, 'user') else 'ANONYMOUS', context=request._audit_info),
                    log_level='INFO'
                )
        
        return response


# Custom context processor to make audit info available in templates
def audit_context(request):
    """
    Add audit information to template context
    """
    return {
        'audit_info': getattr(request, '_audit_info', {}),
    }


# Register middleware
from django.utils.deprecation import MiddlewareMixin
AuditMiddleware = MiddlewareMixin(AuditMiddleware)
