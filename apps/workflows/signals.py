"""
Signals for Workflows app
"""

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import (
    AssistedDigitizationRequest, MutationRequest, RecordBlockingRequest
)
from .services import AlertService


@receiver(pre_save, sender=AssistedDigitizationRequest)
def digitization_request_pre_save(sender, instance, **kwargs):
    """
    Handle assisted digitization request pre-save operations
    """
    # Generate request number if not exists
    if not instance.request_number:
        instance.generate_request_number()
    
    # Update overall status based on verification levels
    instance.update_overall_status()


@receiver(post_save, sender=AssistedDigitizationRequest)
def digitization_request_post_save(sender, instance, created, **kwargs):
    """
    Handle assisted digitization request post-save operations
    """
    if created:
        # Log creation for audit
        from apps.audit.utils import log_workflow_action
        try:
            import threading
            local_data = getattr(threading.current_thread(), 'ilrs_user', None)
            if local_data:
                log_workflow_action(
                    user=local_data,
                    action='DIGITIZATION_REQUEST_CREATED',
                    workflow_object=instance,
                    details={
                        'request_number': instance.request_number,
                        'ulpid': instance.land_parcel.ulpid
                    }
                )
        except:
            pass


@receiver(pre_save, sender=MutationRequest)
def mutation_request_pre_save(sender, instance, **kwargs):
    """
    Handle mutation request pre-save operations
    """
    # Generate mutation number if not exists
    if not instance.mutation_number:
        instance.generate_mutation_number()
    
    # Update overall status based on workflow stages
    instance.update_overall_status()


@receiver(post_save, sender=MutationRequest)
def mutation_request_post_save(sender, instance, created, **kwargs):
    """
    Handle mutation request post-save operations
    """
    if created:
        # Log creation for audit
        from apps.audit.utils import log_workflow_action
        try:
            import threading
            local_data = getattr(threading.current_thread(), 'ilrs_user', None)
            if local_data:
                log_workflow_action(
                    user=local_data,
                    action='MUTATION_REQUEST_CREATED',
                    workflow_object=instance,
                    details={
                        'mutation_number': instance.mutation_number,
                        'ulpid': instance.land_parcel.ulpid,
                        'mutation_type': instance.mutation_type
                    }
                )
        except:
            pass


@receiver(pre_save, sender=RecordBlockingRequest)
def blocking_request_pre_save(sender, instance, **kwargs):
    """
    Handle record blocking request pre-save operations
    """
    # Generate blocking number if not exists
    if not instance.blocking_number:
        instance.generate_blocking_number()
    
    # Update overall status based on workflow stages
    instance.update_overall_status()
    
    # Set contest deadline (30 days from implementation)
    if instance.contest_allowed and not instance.contest_deadline and instance.implemented_date:
        from datetime import timedelta
        instance.contest_deadline = instance.implemented_date + timedelta(days=30)


@receiver(post_save, sender=RecordBlockingRequest)
def blocking_request_post_save(sender, instance, created, **kwargs):
    """
    Handle record blocking request post-save operations
    """
    if created:
        # Log creation for audit
        from apps.audit.utils import log_workflow_action
        try:
            import threading
            local_data = getattr(threading.current_thread(), 'ilrs_user', None)
            if local_data:
                log_workflow_action(
                    user=local_data,
                    action='BLOCKING_REQUEST_CREATED',
                    workflow_object=instance,
                    details={
                        'blocking_number': instance.blocking_number,
                        'ulpid': instance.land_parcel.ulpid,
                        'blocking_reason': instance.blocking_reason
                    }
                )
        except:
            pass
