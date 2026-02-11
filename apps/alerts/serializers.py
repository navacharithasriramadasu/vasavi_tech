"""
Serializers for Alerts app
"""

from rest_framework import serializers
from .models import (
    AlertTemplate, AlertLog, IVRSession, USSDSession,
    NotificationPreference, AlertQueue, DeliveryReport
)
from apps.authentication.serializers import UserSerializer


class AlertTemplateSerializer(serializers.ModelSerializer):
    """Serializer for Alert Template"""
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = AlertTemplate
        fields = [
            'id', 'name', 'alert_type', 'template_content', 'template_language',
            'variables', 'description', 'is_active', 'created_by',
            'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_by', 'created_at', 'updated_at'
        ]


class AlertLogSerializer(serializers.ModelSerializer):
    """Serializer for Alert Log"""
    recipient_name = serializers.CharField(source='recipient.get_full_name', read_only=True)
    sent_by_name = serializers.CharField(source='sent_by.get_full_name', read_only=True)
    
    class Meta:
        model = AlertLog
        fields = [
            'id', 'recipient', 'recipient_name', 'recipient_mobile',
            'alert_type', 'alert_category', 'subject', 'message_content',
            'delivery_status', 'gateway_message_id', 'gateway_response',
            'delivery_timestamp', 'retry_count', 'max_retries',
            'next_retry_at', 'related_object_type', 'related_object_id',
            'context_data', 'sent_by', 'sent_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'recipient', 'created_at', 'updated_at'
        ]


class IVRSessionSerializer(serializers.ModelSerializer):
    """Serializer for IVR Session"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    call_duration_formatted = serializers.SerializerMethodField()
    
    class Meta:
        model = IVRSession
        fields = [
            'id', 'session_id', 'user', 'user_name', 'mobile_number',
            'ivr_flow_id', 'current_step', 'flow_variables',
            'session_status', 'call_duration', 'call_duration_formatted',
            'call_start_time', 'call_end_time', 'dtmf_inputs',
            'voice_recordings', 'final_response', 'outcome_data',
            'gateway_session_id', 'gateway_response',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'session_id', 'user', 'created_at', 'updated_at'
        ]
    
    def get_call_duration_formatted(self, obj):
        """Format call duration as minutes:seconds"""
        if obj.call_duration:
            minutes = obj.call_duration // 60
            seconds = obj.call_duration % 60
            return f"{minutes:02d}:{seconds:02d}"
        return None


class USSDSessionSerializer(serializers.ModelSerializer):
    """Serializer for USSD Session"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    session_duration = serializers.SerializerMethodField()
    
    class Meta:
        model = USSDSession
        fields = [
            'id', 'session_id', 'user', 'user_name', 'mobile_number',
            'ussd_service_code', 'current_menu', 'menu_history',
            'session_variables', 'session_status', 'session_start_time',
            'session_end_time', 'last_activity_time', 'session_duration',
            'user_inputs', 'final_action', 'outcome_data',
            'gateway_session_id', 'gateway_response',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'session_id', 'user', 'created_at', 'updated_at'
        ]
    
    def get_session_duration(self, obj):
        """Calculate session duration"""
        if obj.session_end_time and obj.session_start_time:
            delta = obj.session_end_time - obj.session_start_time
            return delta.total_seconds()
        return None


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    """Serializer for Notification Preference"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = NotificationPreference
        fields = [
            'id', 'user', 'user_name', 'sms_enabled', 'ivr_enabled',
            'ussd_enabled', 'email_enabled', 'mutation_alerts',
            'blocking_alerts', 'verification_alerts', 'security_alerts',
            'system_alerts', 'quiet_hours_start', 'quiet_hours_end',
            'weekend_alerts', 'preferred_language',
            'use_ivr_for_complex_alerts', 'ussd_menu_preference',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'created_at', 'updated_at'
        ]


class AlertQueueSerializer(serializers.ModelSerializer):
    """Serializer for Alert Queue"""
    recipient_user_name = serializers.CharField(source='recipient_user.get_full_name', read_only=True)
    
    class Meta:
        model = AlertQueue
        fields = [
            'id', 'alert_type', 'priority', 'recipient_mobile',
            'recipient_user', 'recipient_user_name', 'message_content',
            'template_variables', 'scheduled_at', 'max_attempts',
            'processing_status', 'attempt_count', 'last_attempt_at',
            'next_attempt_at', 'last_error', 'error_details',
            'related_object_type', 'related_object_id',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at'
        ]


class DeliveryReportSerializer(serializers.ModelSerializer):
    """Serializer for Delivery Report"""
    alert_log_details = serializers.SerializerMethodField()
    
    class Meta:
        model = DeliveryReport
        fields = [
            'id', 'gateway_name', 'gateway_message_id',
            'gateway_response_id', 'delivery_status', 'delivery_code',
            'delivery_message', 'sent_timestamp', 'delivered_timestamp',
            'report_timestamp', 'alert_log', 'alert_log_details',
            'raw_response'
        ]
        read_only_fields = [
            'id', 'report_timestamp'
        ]
    
    def get_alert_log_details(self, obj):
        """Get related alert log details"""
        if obj.alert_log:
            return {
                'alert_type': obj.alert_log.alert_type,
                'alert_category': obj.alert_log.alert_category,
                'recipient_mobile': obj.alert_log.recipient_mobile,
                'created_at': obj.alert_log.created_at
            }
        return None


class SendAlertSerializer(serializers.Serializer):
    """Serializer for sending custom alerts"""
    recipient_mobile = serializers.CharField(max_length=15)
    alert_type = serializers.ChoiceField(
        choices=['SMS', 'IVR', 'USSD', 'EMAIL'],
        default='SMS'
    )
    message = serializers.CharField(max_length=1000)
    alert_category = serializers.ChoiceField(
        choices=[
            ('MUTATION_REQUEST', 'Mutation Request'),
            ('MUTATION_CONSENT', 'Mutation Consent'),
            ('BLOCKING_REQUEST', 'Blocking Request'),
            ('BLOCKING_NOTICE', 'Blocking Notice'),
            ('VERIFICATION_REQUIRED', 'Verification Required'),
            ('APPROVAL_NOTICE', 'Approval Notice'),
            ('REJECTION_NOTICE', 'Rejection Notice'),
            ('SYSTEM_ALERT', 'System Alert'),
            ('SECURITY_ALERT', 'Security Alert'),
        ],
        default='SYSTEM_ALERT'
    )
    subject = serializers.CharField(max_length=200, required=False, allow_blank=True)


class IVRWebhookSerializer(serializers.Serializer):
    """Serializer for IVR webhook data"""
    session_id = serializers.CharField(max_length=100)
    event_type = serializers.ChoiceField(choices=['start', 'input', 'end'])
    mobile_number = serializers.CharField(max_length=15, required=False)
    dtmf_input = serializers.CharField(max_length=10, required=False)


class USSDWebhookSerializer(serializers.Serializer):
    """Serializer for USSD webhook data"""
    session_id = serializers.CharField(max_length=100)
    mobile_number = serializers.CharField(max_length=15)
    input = serializers.CharField(max_length=100)
    service_code = serializers.CharField(max_length=20)


class DeliveryReportWebhookSerializer(serializers.Serializer):
    """Serializer for delivery report webhook"""
    gateway_name = serializers.CharField(max_length=50)
    gateway_message_id = serializers.CharField(max_length=100)
    delivery_status = serializers.CharField(max_length=20)
    delivery_code = serializers.CharField(max_length=20, required=False)
    delivery_message = serializers.CharField(required=False)
    delivered_timestamp = serializers.DateTimeField(required=False)


class NotificationStatisticsSerializer(serializers.Serializer):
    """Serializer for notification statistics"""
    total_alerts = serializers.IntegerField()
    alerts_by_type = serializers.DictField()
    alerts_by_status = serializers.DictField()
    delivery_rate = serializers.FloatField()
    average_delivery_time = serializers.FloatField()
    failed_alerts = serializers.IntegerField()
    queued_alerts = serializers.IntegerField()
