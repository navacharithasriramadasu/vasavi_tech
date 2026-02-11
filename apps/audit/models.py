"""
Audit Logging Models for ILRS
Immutable append-only audit logs stored in MongoDB
"""

import uuid
import json
from datetime import datetime
from django.conf import settings
from django.utils import timezone
from django.contrib.auth import get_user_model

try:
    from mongoengine import Document, EmbeddedDocument, fields
    MONGODB_AVAILABLE = True
except ImportError:
    MONGODB_AVAILABLE = False
    # Fallback to Django models if MongoDB not available
    from django.db import models

User = get_user_model()

if MONGODB_AVAILABLE:
    class AuditLog(Document):
        """
        Immutable audit log stored in MongoDB
        """
        # Basic information
        log_id = fields.StringField(required=True, unique=True)
        timestamp = fields.DateTimeField(required=True, default=timezone.now)
        log_level = fields.StringField(required=True, choices=[
            ('INFO', 'Info'),
            ('WARNING', 'Warning'),
            ('ERROR', 'Error'),
            ('CRITICAL', 'Critical'),
            ('SECURITY', 'Security'),
        ])
        
        # User information
        user_id = fields.StringField(required=True)
        user_type = fields.StringField(required=True)
        user_name = fields.StringField()
        user_mobile = fields.StringField()
        
        # Action information
        action_type = fields.StringField(required=True)
        action_category = fields.StringField(required=True)
        action_details = fields.DictField()
        
        # Resource information
        resource_type = fields.StringField(required=True)
        resource_id = fields.StringField()
        resource_data = fields.DictField()
        
        # System information
        ip_address = fields.StringField()
        user_agent = fields.StringField()
        session_id = fields.StringField()
        
        # Location information
        geolocation = fields.DictField()
        device_info = fields.DictField()
        
        # Risk and security information
        risk_score = fields.FloatField(min_value=0.0, max_value=100.0)
        security_flags = fields.ListField(fields.StringField())
        
        # Workflow information
        workflow_step = fields.StringField()
        workflow_status = fields.StringField()
        approval_chain = fields.ListField(fields.DictField())
        
        # Integration information
        ai_insights = fields.DictField()
        alert_delivery_status = fields.StringField()
        external_system_references = fields.DictField()
        
        # Metadata
        correlation_id = fields.StringField()
        parent_log_id = fields.StringField()
        tags = fields.ListField(fields.StringField())
        
        # Technical details
        execution_time_ms = fields.IntField()
        database_queries = fields.ListField(fields.DictField())
        error_details = fields.DictField()
        
        # Compliance and legal
        compliance_flags = fields.ListField(fields.StringField())
        legal_hold = fields.BooleanField(default=False)
        data_retention_days = fields.IntField(default=2555)  # 7 years
        
        # Immutable flag
        is_immutable = fields.BooleanField(default=True)
        
        meta = {
            'collection': 'audit_logs',
            'indexes': [
                'timestamp',
                'user_id',
                'action_type',
                'resource_type',
                'resource_id',
                'log_level',
                'correlation_id',
                'parent_log_id',
                'tags',
                'risk_score',
                'security_flags',
                'workflow_status'
            ]
        }
        
        def save(self, *args, **kwargs):
            """Override save to ensure immutability"""
            if self.pk and self.is_immutable:
                raise ValueError("Audit logs are immutable and cannot be modified")
            super().save(*args, **kwargs)
        
        def __str__(self):
            return f"AuditLog {self.log_id} - {self.action_type} by {self.user_name} at {self.timestamp}"

else:
    # Fallback Django models if MongoDB not available
    class AuditLog(models.Model):
        """
        Fallback audit log model for Django ORM
        """
        id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
        log_id = models.CharField(max_length=100, unique=True, db_index=True)
        timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
        log_level = models.CharField(
            max_length=20,
            choices=[
                ('INFO', 'Info'),
                ('WARNING', 'Warning'),
                ('ERROR', 'Error'),
                ('CRITICAL', 'Critical'),
                ('SECURITY', 'Security'),
            ]
        )
        
        # User information
        user_id = models.CharField(max_length=100, db_index=True)
        user_type = models.CharField(max_length=50, db_index=True)
        user_name = models.CharField(max_length=200)
        user_mobile = models.CharField(max_length=20, db_index=True)
        
        # Action information
        action_type = models.CharField(max_length=100, db_index=True)
        action_category = models.CharField(max_length=100, db_index=True)
        action_details = models.JSONField(default=dict)
        
        # Resource information
        resource_type = models.CharField(max_length=100, db_index=True)
        resource_id = models.CharField(max_length=100, db_index=True)
        resource_data = models.JSONField(default=dict)
        
        # System information
        ip_address = models.GenericIPAddressField(null=True, blank=True)
        user_agent = models.TextField(null=True, blank=True)
        session_id = models.CharField(max_length=100, null=True, blank=True)
        
        # Location information
        geolocation = models.JSONField(default=dict)
        device_info = models.JSONField(default=dict)
        
        # Risk and security information
        risk_score = models.FloatField(default=0.0, db_index=True)
        security_flags = models.JSONField(default=list)
        
        # Workflow information
        workflow_step = models.CharField(max_length=100, null=True, blank=True)
        workflow_status = models.CharField(max_length=100, null=True, blank=True)
        approval_chain = models.JSONField(default=list)
        
        # Integration information
        ai_insights = models.JSONField(default=dict)
        alert_delivery_status = models.CharField(max_length=50, null=True, blank=True)
        external_system_references = models.JSONField(default=dict)
        
        # Metadata
        correlation_id = models.CharField(max_length=100, null=True, blank=True, db_index=True)
        parent_log_id = models.CharField(max_length=100, null=True, blank=True)
        tags = models.JSONField(default=list)
        
        # Technical details
        execution_time_ms = models.IntegerField(null=True, blank=True)
        database_queries = models.JSONField(default=list)
        error_details = models.JSONField(default=dict)
        
        # Compliance and legal
        compliance_flags = models.JSONField(default=list)
        legal_hold = models.BooleanField(default=False)
        data_retention_days = models.IntegerField(default=2555)
        
        # Immutable flag
        is_immutable = models.BooleanField(default=True)
        
        class Meta:
            db_table = 'audit_logs'
            verbose_name = 'Audit Log'
            verbose_name_plural = 'Audit Logs'
            indexes = [
                models.Index(fields=['timestamp']),
                models.Index(fields=['user_id']),
                models.Index(fields=['action_type']),
                models.Index(fields=['resource_type']),
                models.Index(fields=['resource_id']),
                models.Index(fields=['log_level']),
                models.Index(fields=['correlation_id']),
                models.Index(fields=['parent_log_id']),
                models.Index(fields=['risk_score']),
            ]
        
        def save(self, *args, **kwargs):
            """Override save to ensure immutability"""
            if self.pk and self.is_immutable:
                raise ValueError("Audit logs are immutable and cannot be modified")
            super().save(*args, **kwargs)
        
        def __str__(self):
            return f"AuditLog {self.log_id} - {self.action_type} by {self.user_name} at {self.timestamp}"


class AuditLogManager:
    """
    Manager for audit log operations
    """
    
    @staticmethod
    def log_action(user, action_type, action_category, resource_type=None,
                   resource_id=None, resource_data=None, action_details=None,
                   log_level='INFO', ip_address=None, user_agent=None,
                   session_id=None, geolocation=None, device_info=None,
                   risk_score=0.0, security_flags=None, workflow_step=None,
                   workflow_status=None, approval_chain=None, ai_insights=None,
                   alert_delivery_status=None, external_system_refs=None,
                   correlation_id=None, parent_log_id=None, tags=None,
                   execution_time_ms=None, database_queries=None,
                   error_details=None, compliance_flags=None, legal_hold=False):
        """
        Create an immutable audit log entry
        """
        try:
            # Generate unique log ID
            log_id = str(uuid.uuid4())
            
            # Prepare log data
            log_data = {
                'log_id': log_id,
                'timestamp': timezone.now(),
                'log_level': log_level,
                'user_id': str(user.id) if user else 'anonymous',
                'user_type': user.user_type if user else 'anonymous',
                'user_name': user.get_full_name() if user else 'Anonymous',
                'user_mobile': user.mobile_number if user else None,
                'action_type': action_type,
                'action_category': action_category,
                'action_details': action_details or {},
                'resource_type': resource_type,
                'resource_id': resource_id,
                'resource_data': resource_data or {},
                'ip_address': ip_address,
                'user_agent': user_agent,
                'session_id': session_id,
                'geolocation': geolocation or {},
                'device_info': device_info or {},
                'risk_score': risk_score,
                'security_flags': security_flags or [],
                'workflow_step': workflow_step,
                'workflow_status': workflow_status,
                'approval_chain': approval_chain or [],
                'ai_insights': ai_insights or {},
                'alert_delivery_status': alert_delivery_status,
                'external_system_references': external_system_refs or {},
                'correlation_id': correlation_id,
                'parent_log_id': parent_log_id,
                'tags': tags or [],
                'execution_time_ms': execution_time_ms,
                'database_queries': database_queries or [],
                'error_details': error_details or {},
                'compliance_flags': compliance_flags or [],
                'legal_hold': legal_hold,
                'data_retention_days': 2555,  # 7 years
                'is_immutable': True
            }
            
            # Create audit log
            if MONGODB_AVAILABLE:
                audit_log = AuditLog(**log_data)
                audit_log.save()
                return audit_log
            else:
                # Fallback to Django ORM
                audit_log = AuditLog.objects.create(**log_data)
                return audit_log
                
        except Exception as e:
            print(f"Error creating audit log: {e}")
            return None
    
    @staticmethod
    def log_land_action(user, action, land_parcel, details=None, **kwargs):
        """
        Log land-related actions
        """
        return AuditLogManager.log_action(
            user=user,
            action_type=action,
            action_category='LAND_REGISTRY',
            resource_type='LandParcel',
            resource_id=str(land_parcel.id) if land_parcel else None,
            resource_data={
                'ulpid': land_parcel.ulpid if land_parcel else None,
                'survey_number': land_parcel.survey_number.survey_number if land_parcel else None,
                'area': float(land_parcel.area) if land_parcel else None,
                'ownership_type': land_parcel.ownership_type if land_parcel else None,
            },
            action_details=details,
            **kwargs
        )
    
    @staticmethod
    def log_workflow_action(user, action, workflow_object, details=None, **kwargs):
        """
        Log workflow actions
        """
        return AuditLogManager.log_action(
            user=user,
            action_type=action,
            action_category='WORKFLOW',
            resource_type=workflow_object.__class__.__name__,
            resource_id=str(workflow_object.id) if workflow_object else None,
            resource_data={
                'object_data': {
                    'id': str(workflow_object.id),
                    'type': workflow_object.__class__.__name__,
                }
            },
            action_details=details,
            workflow_step=getattr(workflow_object, 'current_step', None),
            workflow_status=getattr(workflow_object, 'overall_status', None),
            **kwargs
        )
    
    @staticmethod
    def log_alert_action(user, action, alert_object, details=None, **kwargs):
        """
        Log alert actions
        """
        return AuditLogManager.log_action(
            user=user,
            action_type=action,
            action_category='ALERT',
            resource_type=alert_object.__class__.__name__,
            resource_id=str(alert_object.id) if alert_object else None,
            resource_data={
                'alert_type': getattr(alert_object, 'alert_type', None),
                'recipient': getattr(alert_object, 'recipient_mobile', None),
                'delivery_status': getattr(alert_object, 'delivery_status', None),
            },
            action_details=details,
            **kwargs
        )
    
    @staticmethod
    def log_ai_action(user, action, ai_object, details=None, **kwargs):
        """
        Log AI-related actions
        """
        return AuditLogManager.log_action(
            user=user,
            action_type=action,
            action_category='AI_ENGINE',
            resource_type=ai_object.__class__.__name__,
            resource_id=str(ai_object.id) if ai_object else None,
            resource_data={
                'model_type': getattr(ai_object, 'model_type', None),
                'confidence_score': getattr(ai_object, 'confidence_score', None),
                'risk_level': getattr(ai_object, 'risk_level', None),
            },
            action_details=details,
            ai_insights={
                'model_version': getattr(ai_object, 'model_version', None),
                'prediction_type': getattr(ai_object, 'prediction_type', None),
            },
            **kwargs
        )
    
    @staticmethod
    def log_security_event(user, event_type, severity='WARNING', details=None, **kwargs):
        """
        Log security events
        """
        return AuditLogManager.log_action(
            user=user,
            action_type=event_type,
            action_category='SECURITY',
            resource_type='SYSTEM',
            resource_id=None,
            resource_data={},
            action_details=details,
            log_level=severity,
            security_flags=[event_type],
            legal_hold=severity in ['CRITICAL', 'ERROR'],
            **kwargs
        )
    
    @staticmethod
    def get_audit_logs(user=None, start_date=None, end_date=None, 
                        action_type=None, resource_type=None, 
                        log_level=None, limit=100):
        """
        Retrieve audit logs with filtering
        """
        try:
            if MONGODB_AVAILABLE:
                queryset = AuditLog.objects
                
                # Apply filters
                if user:
                    queryset = queryset.filter(user_id=str(user.id))
                
                if start_date:
                    queryset = queryset.filter(timestamp__gte=start_date)
                
                if end_date:
                    queryset = queryset.filter(timestamp__lte=end_date)
                
                if action_type:
                    queryset = queryset.filter(action_type=action_type)
                
                if resource_type:
                    queryset = queryset.filter(resource_type=resource_type)
                
                if log_level:
                    queryset = queryset.filter(log_level=log_level)
                
                # Order by timestamp descending and limit
                logs = queryset.order_by('-timestamp').limit(limit)
                
                return list(logs)
            else:
                # Fallback to Django ORM
                queryset = AuditLog.objects.all()
                
                # Apply filters
                if user:
                    queryset = queryset.filter(user_id=str(user.id))
                
                if start_date:
                    queryset = queryset.filter(timestamp__gte=start_date)
                
                if end_date:
                    queryset = queryset.filter(timestamp__lte=end_date)
                
                if action_type:
                    queryset = queryset.filter(action_type=action_type)
                
                if resource_type:
                    queryset = queryset.filter(resource_type=resource_type)
                
                if log_level:
                    queryset = queryset.filter(log_level=log_level)
                
                # Order by timestamp descending and limit
                logs = queryset.order_by('-timestamp')[:limit]
                
                return list(logs)
                
        except Exception as e:
            print(f"Error retrieving audit logs: {e}")
            return []
    
    @staticmethod
    def get_user_activity_summary(user, days=30):
        """
        Get activity summary for a user
        """
        try:
            end_date = timezone.now()
            start_date = end_date - timezone.timedelta(days=days)
            
            logs = AuditLogManager.get_audit_logs(
                user=user,
                start_date=start_date,
                end_date=end_date
            )
            
            # Analyze activity
            summary = {
                'total_actions': len(logs),
                'action_types': {},
                'risk_scores': [],
                'daily_activity': {},
                'high_risk_count': 0,
                'security_events': 0
            }
            
            for log in logs:
                # Count action types
                action_type = log.action_type if hasattr(log, 'action_type') else 'UNKNOWN'
                summary['action_types'][action_type] = summary['action_types'].get(action_type, 0) + 1
                
                # Collect risk scores
                risk_score = log.risk_score if hasattr(log, 'risk_score') else 0
                summary['risk_scores'].append(risk_score)
                
                # Count high risk and security events
                if risk_score >= 70:
                    summary['high_risk_count'] += 1
                
                if hasattr(log, 'security_flags') and log.security_flags:
                    summary['security_events'] += len(log.security_flags)
            
            # Calculate average risk score
            if summary['risk_scores']:
                summary['average_risk_score'] = sum(summary['risk_scores']) / len(summary['risk_scores'])
            
            return summary
            
        except Exception as e:
            print(f"Error generating activity summary: {e}")
            return {}
    
    @staticmethod
    def cleanup_old_logs(days=2555):
        """
        Clean up audit logs older than specified days (default 7 years)
        """
        try:
            cutoff_date = timezone.now() - timezone.timedelta(days=days)
            
            if MONGODB_AVAILABLE:
                # MongoDB cleanup
                deleted_count = AuditLog.objects.filter(
                    timestamp__lt=cutoff_date
                ).delete()
            else:
                # Django ORM cleanup
                deleted_count = AuditLog.objects.filter(
                    timestamp__lt=cutoff_date
                ).delete()[0]
            
            return deleted_count
            
        except Exception as e:
            print(f"Error cleaning up old logs: {e}")
            return 0
