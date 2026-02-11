"""
Signals for AI Engine app
"""

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import (
    FraudRiskAssessment, DocumentAnalysis, AnomalyDetection,
    ModelPrediction, LearningFeedback
)


@receiver(post_save, sender=FraudRiskAssessment)
def fraud_risk_assessment_post_save(sender, instance, created, **kwargs):
    """
    Handle fraud risk assessment post-save operations
    """
    if created:
        # Log high-risk assessments for vigilance
        if instance.risk_level in ['HIGH', 'CRITICAL']:
            from apps.alerts.services import AlertService
            from apps.authentication.models import User
            
            # Notify vigilance officers
            vigilance_users = User.objects.filter(user_type='VIGILANCE', is_active=True)
            
            for vigilance_user in vigilance_users:
                AlertService.send_alert(
                    recipient=vigilance_user,
                    alert_type='SMS',
                    alert_category='SECURITY_ALERT',
                    message=f"High risk fraud assessment: {instance.risk_level} ({instance.overall_risk_score}) for {instance.related_object_type}:{instance.related_object_id}",
                    context_data={
                        'assessment_id': str(instance.id),
                        'risk_level': instance.risk_level,
                        'risk_score': float(instance.overall_risk_score)
                    }
                )


@receiver(post_save, sender=DocumentAnalysis)
def document_analysis_post_save(sender, instance, created, **kwargs):
    """
    Handle document analysis post-save operations
    """
    if created and instance.is_fake_suspected:
        # Log fake document detection
        from apps.audit.utils import log_ai_action
        
        try:
            log_ai_action(
                action='FAKE_DOCUMENT_DETECTED',
                ai_object=instance,
                details={
                    'document_type': instance.document_type,
                    'fake_probability': float(instance.fake_probability),
                    'file_hash': instance.file_hash
                }
            )
        except:
            pass


@receiver(post_save, sender=AnomalyDetection)
def anomaly_detection_post_save(sender, instance, created, **kwargs):
    """
    Handle anomaly detection post-save operations
    """
    if created:
        # Log critical anomalies
        if instance.severity_level == 'CRITICAL':
            from apps.alerts.services import AlertService
            from apps.authentication.models import User
            
            # Notify relevant users
            if instance.related_user:
                AlertService.send_alert(
                    recipient=instance.related_user,
                    alert_type='SMS',
                    alert_category='SECURITY_ALERT',
                    message=f"Critical anomaly detected in your account. Immediate action required.",
                    context_data={
                        'anomaly_type': instance.anomaly_type,
                        'severity': instance.severity_level
                    }
                )
            
            # Notify vigilance
            vigilance_users = User.objects.filter(user_type='VIGILANCE', is_active=True)
            
            for vigilance_user in vigilance_users:
                AlertService.send_alert(
                    recipient=vigilance_user,
                    alert_type='SMS',
                    alert_category='SECURITY_ALERT',
                    message=f"Critical anomaly detected: {instance.anomaly_type} for user {instance.related_user.get_full_name() if instance.related_user else 'Unknown'}",
                    context_data={
                        'anomaly_id': str(instance.id),
                        'anomaly_type': instance.anomaly_type,
                        'severity': instance.severity_level,
                        'user_id': str(instance.related_user.id) if instance.related_user else None
                    }
                )


@receiver(post_save, sender=ModelPrediction)
def model_prediction_post_save(sender, instance, created, **kwargs):
    """
    Handle model prediction post-save operations
    """
    if created:
        # Log predictions for model improvement
        from apps.audit.utils import log_ai_action
        
        try:
            log_ai_action(
                action='MODEL_PREDICTION_MADE',
                ai_object=instance,
                details={
                    'model_name': instance.model.model_name,
                    'prediction_type': instance.prediction_type,
                    'confidence_score': float(instance.confidence_score)
                }
            )
        except:
            pass


@receiver(post_save, sender=LearningFeedback)
def learning_feedback_post_save(sender, instance, created, **kwargs):
    """
    Handle learning feedback post-save operations
    """
    if created:
        # Update prediction with feedback
        if instance.prediction:
            instance.prediction.prediction_correct = (
                instance.feedback_type == 'CONFIRMATION'
            )
            instance.prediction.actual_outcome = {
                'feedback_type': instance.feedback_type,
                'human_assessment': instance.human_assessment,
                'confidence_rating': instance.confidence_rating
            }
            instance.prediction.save(update_fields=['prediction_correct', 'actual_outcome'])
        
        # Log feedback for model improvement
        from apps.audit.utils import log_ai_action
        
        try:
            log_ai_action(
                action='LEARNING_FEEDBACK_RECEIVED',
                ai_object=instance,
                details={
                    'feedback_type': instance.feedback_type,
                    'confidence_rating': instance.confidence_rating,
                    'model_name': instance.prediction.model.model_name if instance.prediction else None
                }
            )
        except:
            pass
