"""
Signals for Alerts app
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from .models import AlertLog, IVRSession, USSDSession


@receiver(post_save, sender=AlertLog)
def alert_log_post_save(sender, instance, created, **kwargs):
    """
    Handle alert log post-save operations
    """
    if created:
        # If alert failed and retry is possible, schedule retry
        if (instance.delivery_status == 'FAILED' and 
            instance.retry_count < instance.max_retries):
            
            from .services import AlertService
            from datetime import timedelta
            
            # Schedule retry
            retry_delay = timedelta(minutes=5 * (instance.retry_count + 1))
            instance.next_retry_at = timezone.now() + retry_delay
            instance.save(update_fields=['next_retry_at'])
            
            # Add to queue for retry
            AlertService._queue_alert(
                recipient=instance.recipient,
                alert_type=instance.alert_type,
                alert_category=instance.alert_category,
                message=instance.message_content,
                context_data=instance.context_data,
                related_object_type=instance.related_object_type,
                related_object_id=instance.related_object_id,
                scheduled_at=instance.next_retry_at
            )


@receiver(post_save, sender=IVRSession)
def ivr_session_post_save(sender, instance, created, **kwargs):
    """
    Handle IVR session post-save operations
    """
    if created:
        # Log session creation for audit
        from apps.audit.utils import log_alert_action
        try:
            log_alert_action(
                user=instance.user,
                action='IVR_SESSION_STARTED',
                alert_object=instance,
                details={
                    'session_id': instance.session_id,
                    'ivr_flow_id': instance.ivr_flow_id,
                    'mobile_number': instance.mobile_number
                }
            )
        except:
            pass
    
    elif instance.session_status == 'COMPLETED':
        # Log session completion
        from apps.audit.utils import log_alert_action
        try:
            log_alert_action(
                user=instance.user,
                action='IVR_SESSION_COMPLETED',
                alert_object=instance,
                details={
                    'session_id': instance.session_id,
                    'final_response': instance.final_response,
                    'call_duration': instance.call_duration
                }
            )
        except:
            pass


@receiver(post_save, sender=USSDSession)
def ussd_session_post_save(sender, instance, created, **kwargs):
    """
    Handle USSD session post-save operations
    """
    if created:
        # Log session creation for audit
        from apps.audit.utils import log_alert_action
        try:
            log_alert_action(
                user=instance.user,
                action='USSD_SESSION_STARTED',
                alert_object=instance,
                details={
                    'session_id': instance.session_id,
                    'ussd_service_code': instance.ussd_service_code,
                    'mobile_number': instance.mobile_number
                }
            )
        except:
            pass
    
    elif instance.session_status == 'COMPLETED':
        # Log session completion
        from apps.audit.utils import log_alert_action
        try:
            log_alert_action(
                user=instance.user,
                action='USSD_SESSION_COMPLETED',
                alert_object=instance,
                details={
                    'session_id': instance.session_id,
                    'final_action': instance.final_action,
                    'user_inputs': instance.user_inputs
                }
            )
        except:
            pass
