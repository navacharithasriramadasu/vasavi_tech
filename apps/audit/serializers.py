"""
Serializers for Audit app
"""

from rest_framework import serializers
from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    """Serializer for Audit Log"""
    user_name = serializers.CharField(source='user_name', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'log_id', 'timestamp', 'log_level', 'user_id',
            'user_type', 'user_name', 'user_mobile',
            'action_type', 'action_category', 'action_details',
            'resource_type', 'resource_id', 'resource_data',
            'ip_address', 'user_agent', 'session_id',
            'geolocation', 'device_info', 'risk_score',
            'security_flags', 'workflow_step', 'workflow_status',
            'approval_chain', 'ai_insights', 'alert_delivery_status',
            'external_system_references', 'correlation_id',
            'parent_log_id', 'tags', 'execution_time_ms',
            'database_queries', 'error_details',
            'compliance_flags', 'legal_hold',
            'data_retention_days', 'is_immutable',
            'created_at'
        ]
        read_only_fields = [
            'id', 'log_id', 'timestamp', 'created_at', 'is_immutable'
        ]


class AuditLogCreateSerializer(serializers.Serializer):
    """Serializer for creating audit logs"""
    action_type = serializers.CharField(max_length=100)
    action_category = serializers.CharField(max_length=100)
    action_details = serializers.DictField(default=dict)
    resource_type = serializers.CharField(max_length=100, required=False)
    resource_id = serializers.CharField(max_length=100, required=False)
    resource_data = serializers.DictField(default=dict)
    log_level = serializers.ChoiceField(
        choices=[
            ('INFO', 'Info'),
            ('WARNING', 'Warning'),
            ('ERROR', 'Error'),
            ('CRITICAL', 'Critical'),
            ('SECURITY', 'Security'),
        ],
        default='INFO'
    )
    risk_score = serializers.FloatField(min_value=0.0, max_value=100.0, default=0.0)
    security_flags = serializers.ListField(
        child=serializers.CharField(max_length=100),
        default=list
    )
    workflow_step = serializers.CharField(max_length=100, required=False)
    workflow_status = serializers.CharField(max_length=100, required=False)
    approval_chain = serializers.ListField(
        child=serializers.DictField(),
        default=list
    )
    ai_insights = serializers.DictField(default=dict)
    alert_delivery_status = serializers.CharField(max_length=50, required=False)
    external_system_references = serializers.DictField(default=dict)
    correlation_id = serializers.CharField(max_length=100, required=False)
    parent_log_id = serializers.CharField(max_length=100, required=False)
    tags = serializers.ListField(
        child=serializers.CharField(max_length=50),
        default=list
    )
    compliance_flags = serializers.ListField(
        child=serializers.CharField(max_length=100),
        default=list
    )
    legal_hold = serializers.BooleanField(default=False)
    data_retention_days = serializers.IntegerField(default=2555)


class UserActivitySummarySerializer(serializers.Serializer):
    """Serializer for user activity summary"""
    total_actions = serializers.IntegerField()
    action_types = serializers.DictField()
    risk_scores = serializers.ListField()
    daily_activity = serializers.DictField()
    high_risk_count = serializers.IntegerField()
    security_events = serializers.IntegerField()


class SystemAuditStatsSerializer(serializers.Serializer):
    """Serializer for system audit statistics"""
    period = serializers.CharField(max_length=20)
    total_logs = serializers.IntegerField()
    log_levels = serializers.DictField()
    action_types = serializers.DictField()
    resource_types = serializers.DictField()
    user_types = serializers.DictField()
    risk_distribution = serializers.DictField()
    security_events = serializers.IntegerField()
    high_risk_actions = serializers.IntegerField()
    daily_activity = serializers.DictField()
    top_users = serializers.ListField()
    top_resources = serializers.ListField()
    error_rate = serializers.FloatField()
    average_execution_time = serializers.FloatField()


class ComplianceReportSerializer(serializers.Serializer):
    """Serializer for compliance report"""
    report_period = serializers.CharField(max_length=20)
    generated_at = serializers.DateTimeField()
    generated_by = serializers.CharField(max_length=200)
    total_audited_actions = serializers.IntegerField()
    compliance_summary = serializers.DictField()
    recommendations = serializers.ListField()
    violations = serializers.ListField()


class AuditLogExportSerializer(serializers.Serializer):
    """Serializer for audit log export"""
    export_format = serializers.ChoiceField(
        choices=['json', 'csv'],
        default='json'
    )
    start_date = serializers.DateTimeField(required=False)
    end_date = serializers.DateTimeField(required=False)
    action_type = serializers.CharField(max_length=100, required=False)
    resource_type = serializers.CharField(max_length=100, required=False)
    log_level = serializers.ChoiceField(
        choices=[
            ('INFO', 'Info'),
            ('WARNING', 'Warning'),
            ('ERROR', 'Error'),
            ('CRITICAL', 'Critical'),
            ('SECURITY', 'Security'),
        ],
        required=False
    )
    limit = serializers.IntegerField(default=100)
    user_id = serializers.CharField(max_length=100, required=False)
