"""
Signals for Land Registry app
"""

from django.db.models.signals import post_save, pre_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from .models import LandParcel, LandOwnershipHistory, LandDocument


@receiver(pre_save, sender=LandParcel)
def land_parcel_pre_save(sender, instance, **kwargs):
    """
    Handle land parcel pre-save operations
    """
    # Generate ULPID if not exists
    if not instance.ulpid:
        from .utils import generate_ulpid
        instance.ulpid = generate_ulpid(instance.survey_number, instance.parcel_number)
    
    # Calculate centroid if geometry is set but centroid is not
    if instance.geometry and not instance.centroid:
        from .utils import calculate_parcel_centroid
        instance.centroid = calculate_parcel_centroid(instance.geometry)


@receiver(post_save, sender=LandParcel)
def land_parcel_post_save(sender, instance, created, **kwargs):
    """
    Handle land parcel post-save operations
    """
    if created:
        # Log creation for audit
        from apps.audit.utils import log_land_action
        try:
            # Get current user from thread local (if available)
            import threading
            local_data = getattr(threading.current_thread(), 'ilrs_user', None)
            if local_data:
                log_land_action(
                    user=local_data,
                    action='LAND_PARCEL_CREATED',
                    land_parcel=instance,
                    details={'ulpid': instance.ulpid}
                )
        except:
            pass


@receiver(post_save, sender=LandOwnershipHistory)
def land_ownership_history_post_save(sender, instance, created, **kwargs):
    """
    Handle ownership history changes
    """
    if created:
        # Update land parcel's last mutation date
        land_parcel = instance.land_parcel
        land_parcel.last_mutation_date = instance.created_at
        land_parcel.save(update_fields=['last_mutation_date'])
        
        # If ownership is transferred, update current owner
        if instance.status == 'APPROVED' and instance.new_owner:
            land_parcel.current_owner = instance.new_owner
            land_parcel.save(update_fields=['current_owner'])
        
        # Log ownership change
        from apps.audit.utils import log_land_action
        try:
            log_land_action(
                user=instance.initiated_by,
                action='OWNERSHIP_CHANGE_INITIATED',
                land_parcel=instance.land_parcel,
                details={
                    'transaction_type': instance.transaction_type,
                    'previous_owner': instance.previous_owner.get_full_name() if instance.previous_owner else None,
                    'new_owner': instance.new_owner.get_full_name(),
                    'status': instance.status
                }
            )
        except:
            pass


@receiver(post_save, sender=LandDocument)
def land_document_post_save(sender, instance, created, **kwargs):
    """
    Handle document upload events
    """
    if created:
        # Trigger AI analysis for document verification
        from apps.ai_engine.tasks import analyze_document
        try:
            analyze_document.delay(str(instance.id))
        except:
            # In case Celery is not available
            pass
        
        # Log document upload
        from apps.audit.utils import log_land_action
        try:
            log_land_action(
                user=instance.uploaded_by,
                action='DOCUMENT_UPLOADED',
                land_parcel=instance.land_parcel,
                details={
                    'document_type': instance.document_type,
                    'document_number': instance.document_number
                }
            )
        except:
            pass


@receiver(post_delete, sender=LandDocument)
def land_document_deleted(sender, instance, **kwargs):
    """
    Handle document deletion
    """
    # Log document deletion
    from apps.audit.utils import log_land_action
    try:
        import threading
        local_data = getattr(threading.current_thread(), 'ilrs_user', None)
        if local_data:
            log_land_action(
                user=local_data,
                action='DOCUMENT_DELETED',
                land_parcel=instance.land_parcel,
                details={
                    'document_type': instance.document_type,
                    'document_number': instance.document_number
                }
            )
    except:
        pass
