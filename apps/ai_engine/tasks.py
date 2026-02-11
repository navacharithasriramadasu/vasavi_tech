"""
Celery tasks for AI Engine operations
Handles async fraud risk assessment, document analysis, and anomaly detection
"""

import uuid
from celery import shared_task
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
import io
import json

from .services import FraudRiskService, DocumentAnalysisService, AnomalyDetectionService
from .models import ModelPrediction
from apps.land_registry.models import LandOwnershipHistory
from apps.authentication.models import User

User = get_user_model()


@shared_task(bind=True)
def assess_fraud_risk(assessment_type, related_object_type, related_object_id, triggered_by=None):
    """
    Async fraud risk assessment task
    """
    try:
        # Get triggered by user
        triggered_by_user = None
        if triggered_by:
            try:
                triggered_by_user = User.objects.get(id=triggered_by)
            except User.DoesNotExist:
                pass
        
        # Perform fraud risk assessment
        assessment = FraudRiskService.assess_fraud_risk(
            assessment_type=assessment_type,
            related_object_type=related_object_type,
            related_object_id=related_object_id,
            triggered_by=triggered_by_user
        )
        
        # Log model prediction
        from .models import PredictionModel
        model = PredictionModel.objects.filter(
            model_type='FRAUD_DETECTION',
            is_active=True,
            is_production=True
        ).first()
        
        if model:
            ModelPrediction.objects.create(
                model=model,
                prediction_type='fraud_risk_assessment',
                input_data={
                    'assessment_type': assessment_type,
                    'related_object_type': related_object_type,
                    'related_object_id': related_object_id
                },
                prediction_result={
                    'overall_risk_score': float(assessment.overall_risk_score),
                    'risk_level': assessment.risk_level,
                    'ai_recommendation': assessment.ai_recommendation
                },
                confidence_score=assessment.confidence_score,
                related_user=triggered_by_user,
                context_data={
                    'task_id': self.request.id,
                    'triggered_by': triggered_by
                }
            )
        
        # Send alerts if high risk
        if assessment.risk_level in ['HIGH', 'CRITICAL']:
            from apps.alerts.services import AlertService
            from apps.land_registry.models import LandParcel
            
            if related_object_type == 'LandParcel':
                try:
                    land_parcel = LandParcel.objects.get(id=uuid.UUID(related_object_id))
                    AlertService.send_alert(
                        recipient=land_parcel.current_owner,
                        alert_type='SMS',
                        alert_category='SECURITY_ALERT',
                        message=f"High risk detected for your land {land_parcel.ulpid}. Please contact revenue office.",
                        context_data={
                            'risk_level': assessment.risk_level,
                            'ulpid': land_parcel.ulpid
                        }
                    )
                except LandParcel.DoesNotExist:
                    pass
        
        return {
            'status': 'success',
            'assessment_id': str(assessment.id),
            'risk_level': assessment.risk_level,
            'risk_score': float(assessment.overall_risk_score)
        }
        
    except Exception as exc:
        self.update_state(
            state='FAILURE',
            meta={'error': str(exc)}
        )
        raise


# Temporarily comment out analyze_document as LandDocument model doesn't exist
# @shared_task(bind=True)
# def analyze_document(document_id, document_type, triggered_by=None):
#     """
#     Async document analysis task
#     """
#     try:
#         # Get triggered by user
#         triggered_by_user = None
#         if triggered_by:
#             try:
#                 triggered_by_user = User.objects.get(id=triggered_by)
#             except User.DoesNotExist:
#                 pass
#         
#         # Perform document analysis
#         analysis = DocumentAnalysisService.analyze_document(
#             document_id=document_id,
#             document_type=document_type,
#             triggered_by=triggered_by_user
#         )
#         
#         # Log model prediction
#         from .models import PredictionModel
#         model = PredictionModel.objects.filter(
#             model_type='FAKE_DOCUMENT',
#             is_active=True,
#             is_production=True
#         ).first()
#         
#         if model:
#             ModelPrediction.objects.create(
#                 model=model,
#                 prediction_type='document_authenticity',
#                 input_data={
#                     'document_id': document_id,
#                     'document_type': document_type
#                 },
#                 prediction_result={
#                     'is_fake_suspected': analysis.is_fake_suspected,
#                     'fake_probability': float(analysis.fake_probability),
#                     'confidence_score': float(analysis.analysis_confidence)
#                 },
#                 confidence_score=analysis.analysis_confidence,
#                 related_user=triggered_by_user,
#                 context_data={
#                     'task_id': self.request.id,
#                     'triggered_by': triggered_by
#                 }
#             )
#         
#         # Send alerts if fake suspected
#         if analysis.is_fake_suspected:
#             from apps.alerts.services import AlertService
#             
#             try:
#                 document = LandDocument.objects.get(id=document_id)
#                 AlertService.send_alert(
#                     recipient=document.uploaded_by,
#                     alert_type='SMS',
#                     alert_category='SECURITY_ALERT',
#                     message=f"Suspicious document detected for {document.land_parcel.ulpid}. Please verify authenticity.",
#                     context_data={
#                         'document_type': document.document_type,
#                         'ulpid': document.land_parcel.ulpid,
#                         'fake_probability': float(analysis.fake_probability)
#                     }
#                 )
#             except LandDocument.DoesNotExist:
#                 pass
#         
#         return {
#             'status': 'success',
#             'analysis_id': str(analysis.id),
#             'is_fake_suspected': analysis.is_fake_suspected,
#             'fake_probability': float(analysis.fake_probability)
#         }
#         
#     except Exception as exc:
#         self.update_state(
#             state='FAILURE',
#             meta={'error': str(exc)}
#         )
#         raise


@shared_task(bind=True)
def detect_anomalies(anomaly_type, time_period='30d', triggered_by=None):
    """
    Async anomaly detection task
    """
    try:
        # Get triggered by user
        triggered_by_user = None
        if triggered_by:
            try:
                triggered_by_user = User.objects.get(id=triggered_by)
            except User.DoesNotExist:
                pass
        
        # Perform anomaly detection
        anomalies = AnomalyDetectionService.detect_anomalies(
            anomaly_type=anomaly_type,
            time_period=time_period,
            triggered_by=triggered_by_user
        )
        
        # Log model prediction
        from .models import PredictionModel
        model = PredictionModel.objects.filter(
            model_type='ANOMALY_DETECTION',
            is_active=True,
            is_production=True
        ).first()
        
        created_anomalies = []
        if model and anomalies:
            for anomaly in anomalies:
                ModelPrediction.objects.create(
                    model=model,
                    prediction_type='anomaly_detection',
                    input_data={
                        'anomaly_type': anomaly_type,
                        'time_period': time_period
                    },
                    prediction_result={
                        'anomaly_detected': True,
                        'severity_level': anomaly['severity'],
                        'deviation_score': float(anomaly['deviation_score'])
                    },
                    confidence_score=anomaly['confidence'],
                    related_user=anomaly.get('user'),
                    related_land_parcel=anomaly.get('land_parcel'),
                    context_data={
                        'task_id': self.request.id,
                        'triggered_by': triggered_by
                    }
                )
                created_anomalies.append(str(anomaly.id))
        
        # Send alerts for critical anomalies
        critical_anomalies = [a for a in anomalies if a['severity'] == 'CRITICAL']
        if critical_anomalies:
            from apps.alerts.services import AlertService
            
            for anomaly_data in critical_anomalies:
                if anomaly_data.get('user'):
                    AlertService.send_alert(
                        recipient=anomaly_data['user'],
                        alert_type='SMS',
                        alert_category='SECURITY_ALERT',
                        message=f"Critical anomaly detected in your account. Immediate action required.",
                        context_data={
                            'anomaly_type': anomaly_type,
                            'severity': 'CRITICAL'
                        }
                    )
        
        return {
            'status': 'success',
            'anomalies_detected': len(anomalies),
            'critical_anomalies': len(critical_anomalies),
            'anomaly_ids': created_anomalies
        }
        
    except Exception as exc:
        self.update_state(
            state='FAILURE',
            meta={'error': str(exc)}
        )
        raise


# Temporarily comment out batch_analyze_documents as LandDocument model doesn't exist
# @shared_task(bind=True)
# def batch_analyze_documents(document_ids):
#     """
#     Batch analyze multiple documents
#     """
#     try:
#         results = []
#         
#         for document_id in document_ids:
#             try:
#                 # Get document
#                 document = LandDocument.objects.get(id=document_id)
#                 
#                 # Analyze document
#                 analysis = DocumentAnalysisService.analyze_document(
#                     document_id=document_id,
#                     document_type=document.document_type
#                 )
#                 
#                 results.append({
#                     'document_id': document_id,
#                     'analysis_id': str(analysis.id),
#                     'is_fake_suspected': analysis.is_fake_suspected,
#                     'fake_probability': float(analysis.fake_probability)
#                 })
#                 
#             except LandDocument.DoesNotExist:
#                 results.append({
#                     'document_id': document_id,
#                     'error': 'Document not found'
#                 })
#             except Exception as e:
#                 results.append({
#                     'document_id': document_id,
#                     'error': str(e)
#                 })
#         
#         return {
#             'status': 'success',
#             'processed_count': len(results),
#             'results': results
#         }
#         
#     except Exception as exc:
#         self.update_state(
#             state='FAILURE',
#             meta={'error': str(exc)}
#         )
#         raise


@shared_task(bind=True)
def periodic_anomaly_scan():
    """
    Periodic anomaly detection task (runs daily)
    """
    try:
        # Scan for different types of anomalies
        anomaly_types = [
            'FREQUENT_MUTATIONS',
            'ABNORMAL_VALUE',
            'OFFICER_BEHAVIOR'
        ]
        
        results = {}
        for anomaly_type in anomaly_types:
            try:
                anomalies = AnomalyDetectionService.detect_anomalies(
                    anomaly_type=anomaly_type,
                    time_period='7d'  # Last 7 days
                )
                
                results[anomaly_type] = {
                    'anomalies_detected': len(anomalies),
                    'critical_count': len([a for a in anomalies if a['severity'] == 'CRITICAL']),
                    'high_count': len([a for a in anomalies if a['severity'] == 'HIGH'])
                }
                
            except Exception as e:
                results[anomaly_type] = {
                    'error': str(e)
                }
        
        # Send summary to vigilance
        total_anomalies = sum(r.get('anomalies_detected', 0) for r in results.values())
        critical_count = sum(r.get('critical_count', 0) for r in results.values())
        
        if critical_count > 0:
            from apps.alerts.services import AlertService
            vigilance_users = User.objects.filter(user_type='VIGILANCE', is_active=True)
            
            for vigilance_user in vigilance_users:
                AlertService.send_alert(
                    recipient=vigilance_user,
                    alert_type='SMS',
                    alert_category='SYSTEM_ALERT',
                    message=f"Periodic scan detected {critical_count} critical anomalies. Immediate review required.",
                    context_data=results
                )
        
        return {
            'status': 'success',
            'scan_results': results,
            'total_anomalies': total_anomalies,
            'critical_anomalies': critical_count
        }
        
    except Exception as exc:
        self.update_state(
            state='FAILURE',
            meta={'error': str(exc)}
        )
        raise


@shared_task(bind=True)
def retrain_models():
    """
    Retrain AI models with new data (weekly task)
    """
    try:
        # This would implement model retraining logic
        # For now, just log that retraining was triggered
        
        from .models import LearningFeedback
        from django.utils import timezone
        
        # Get recent feedback
        recent_feedback = LearningFeedback.objects.filter(
            created_at__gte=timezone.now() - timezone.timedelta(days=7)
        ).count()
        
        return {
            'status': 'success',
            'message': 'Model retraining initiated',
            'feedback_count': recent_feedback,
            'retraining_date': timezone.now().isoformat()
        }
        
    except Exception as exc:
        self.update_state(
            state='FAILURE',
            meta={'error': str(exc)}
        )
        raise


@shared_task(bind=True)
def cleanup_old_predictions():
    """
    Clean up old prediction records (monthly task)
    """
    try:
        from django.utils import timezone
        
        # Delete predictions older than 1 year
        cutoff_date = timezone.now() - timezone.timedelta(days=365)
        
        deleted_count = ModelPrediction.objects.filter(
            created_at__lt=cutoff_date
        ).delete()[0]
        
        return {
            'status': 'success',
            'deleted_count': deleted_count,
            'cutoff_date': cutoff_date.isoformat()
        }
        
    except Exception as exc:
        self.update_state(
            state='FAILURE',
            meta={'error': str(exc)}
        )
        raise


@shared_task(bind=True)
def generate_ai_report():
    """
    Generate comprehensive AI performance report
    """
    try:
        from django.utils import timezone
        from django.db.models import Count, Avg, Max, Min
        from .models import FraudRiskAssessment, DocumentAnalysis, AnomalyDetection
        
        # Calculate statistics for last 30 days
        start_date = timezone.now() - timezone.timedelta(days=30)
        
        # Fraud assessment stats
        fraud_stats = FraudRiskAssessment.objects.filter(
            created_at__gte=start_date
        ).aggregate(
            total=Count('id'),
            avg_risk_score=Avg('overall_risk_score'),
            max_risk_score=Max('overall_risk_score'),
            high_risk_count=Count('id', filter=models.Q(risk_level__in=['HIGH', 'CRITICAL']))
        )
        
        # Document analysis stats
        doc_stats = DocumentAnalysis.objects.filter(
            created_at__gte=start_date
        ).aggregate(
            total=Count('id'),
            fake_suspected_count=Count('id', filter=models.Q(is_fake_suspected=True)),
            avg_confidence=Avg('analysis_confidence')
        )
        
        # Anomaly detection stats
        anomaly_stats = AnomalyDetection.objects.filter(
            created_at__gte=start_date
        ).aggregate(
            total=Count('id'),
            critical_count=Count('id', filter=models.Q(severity_level='CRITICAL')),
            high_count=Count('id', filter=models.Q(severity_level='HIGH'))
        )
        
        report = {
            'report_date': timezone.now().isoformat(),
            'period': 'last_30_days',
            'fraud_assessments': fraud_stats,
            'document_analyses': doc_stats,
            'anomaly_detections': anomaly_stats,
            'summary': {
                'total_ai_operations': (
                    fraud_stats['total'] + 
                    doc_stats['total'] + 
                    anomaly_stats['total']
                ),
                'high_risk_items': (
                    fraud_stats['high_risk_count'] + 
                    doc_stats['fake_suspected_count'] + 
                    anomaly_stats['critical_count'] + anomaly_stats['high_count']
                )
            }
        }
        
        # Save report to file (optional)
        report_filename = f"ai_report_{timezone.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        return {
            'status': 'success',
            'report': report,
            'filename': report_filename
        }
        
    except Exception as exc:
        self.update_state(
            state='FAILURE',
            meta={'error': str(exc)}
        )
        raise
