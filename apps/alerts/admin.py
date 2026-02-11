"""
Admin configuration for Alerts app
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.db.models import Count
from .models import (
    AlertTemplate, AlertLog, IVRSession, USSDSession,
    NotificationPreference, AlertQueue, DeliveryReport
)


@admin.register(AlertTemplate)
class AlertTemplateAdmin(admin.ModelAdmin):
    """Alert Template admin"""
    list_display = [
        'name', 'alert_type', 'template_language', 'is_active',
        'created_by', 'created_at'
    ]
    list_filter = [
        'alert_type', 'template_language', 'is_active', 'created_at'
    ]
    search_fields = [
        'name', 'description', 'template_content'
    ]
    ordering = ['alert_type', 'name']
    readonly_fields = [
        'created_by', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': (
                'name', 'alert_type', 'template_language', 'description', 'is_active'
            )
        }),
        (_('Template Content'), {
            'fields': (
                'template_content', 'variables'
            )
        }),
        (_('Audit'), {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('created_by')


@admin.register(AlertLog)
class AlertLogAdmin(admin.ModelAdmin):
    """Alert Log admin"""
    list_display = [
        'recipient', 'alert_type', 'alert_category', 'delivery_status',
        'gateway_message_id', 'created_at'
    ]
    list_filter = [
        'alert_type', 'alert_category', 'delivery_status',
        'created_at', 'delivery_timestamp'
    ]
    search_fields = [
        'recipient__first_name', 'recipient__last_name',
        'recipient_mobile', 'subject', 'message_content'
    ]
    ordering = ['-created_at']
    readonly_fields = [
        'id', 'recipient', 'alert_type', 'alert_category', 'subject',
        'message_content', 'gateway_message_id', 'gateway_response',
        'delivery_timestamp', 'retry_count', 'max_retries',
        'next_retry_at', 'related_object_type', 'related_object_id',
        'context_data', 'sent_by', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        (_('Recipient Information'), {
            'fields': (
                'recipient', 'recipient_mobile'
            )
        }),
        (_('Alert Details'), {
            'fields': (
                'alert_type', 'alert_category', 'subject', 'message_content'
            )
        }),
        (_('Delivery Information'), {
            'fields': (
                'delivery_status', 'gateway_message_id', 'gateway_response',
                'delivery_timestamp', 'retry_count', 'max_retries',
                'next_retry_at'
            )
        }),
        (_('Context'), {
            'fields': (
                'related_object_type', 'related_object_id', 'context_data'
            ),
            'classes': ('collapse',)
        }),
        (_('Audit'), {
            'fields': ('sent_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('recipient', 'sent_by')


@admin.register(IVRSession)
class IVRSessionAdmin(admin.ModelAdmin):
    """IVR Session admin"""
    list_display = [
        'session_id', 'user', 'mobile_number', 'ivr_flow_id',
        'session_status', 'call_duration', 'call_start_time'
    ]
    list_filter = [
        'ivr_flow_id', 'session_status', 'call_start_time'
    ]
    search_fields = [
        'session_id', 'mobile_number', 'user__first_name',
        'user__last_name', 'final_response'
    ]
    ordering = ['-call_start_time']
    readonly_fields = [
        'id', 'session_id', 'user', 'mobile_number', 'ivr_flow_id',
        'flow_variables', 'call_start_time', 'call_end_time',
        'dtmf_inputs', 'voice_recordings', 'final_response',
        'outcome_data', 'gateway_session_id', 'gateway_response',
        'created_at', 'updated_at'
    ]
    
    fieldsets = (
        (_('Session Information'), {
            'fields': (
                'session_id', 'user', 'mobile_number', 'ivr_flow_id',
                'current_step', 'flow_variables'
            )
        }),
        (_('Call Details'), {
            'fields': (
                'session_status', 'call_duration', 'call_start_time',
                'call_end_time'
            )
        }),
        (_('User Interactions'), {
            'fields': (
                'dtmf_inputs', 'voice_recordings', 'final_response',
                'outcome_data'
            )
        }),
        (_('Technical Details'), {
            'fields': (
                'gateway_session_id', 'gateway_response'
            ),
            'classes': ('collapse',)
        }),
        (_('Audit'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(USSDSession)
class USSDSessionAdmin(admin.ModelAdmin):
    """USSD Session admin"""
    list_display = [
        'session_id', 'user', 'mobile_number', 'ussd_service_code',
        'current_menu', 'session_status', 'session_start_time'
    ]
    list_filter = [
        'ussd_service_code', 'session_status', 'session_start_time'
    ]
    search_fields = [
        'session_id', 'mobile_number', 'user__first_name',
        'user__last_name', 'final_action'
    ]
    ordering = ['-session_start_time']
    readonly_fields = [
        'id', 'session_id', 'user', 'mobile_number', 'ussd_service_code',
        'current_menu', 'menu_history', 'session_variables',
        'session_start_time', 'session_end_time', 'last_activity_time',
        'user_inputs', 'final_action', 'outcome_data',
        'gateway_session_id', 'gateway_response',
        'created_at', 'updated_at'
    ]
    
    fieldsets = (
        (_('Session Information'), {
            'fields': (
                'session_id', 'user', 'mobile_number', 'ussd_service_code',
                'current_menu', 'menu_history', 'session_variables'
            )
        }),
        (_('Session Status'), {
            'fields': (
                'session_status', 'session_start_time', 'session_end_time',
                'last_activity_time'
            )
        }),
        (_('User Interactions'), {
            'fields': (
                'user_inputs', 'final_action', 'outcome_data'
            )
        }),
        (_('Technical Details'), {
            'fields': (
                'gateway_session_id', 'gateway_response'
            ),
            'classes': ('collapse',)
        }),
        (_('Audit'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    """Notification Preference admin"""
    list_display = [
        'user', 'sms_enabled', 'ivr_enabled', 'ussd_enabled',
        'preferred_language', 'created_at'
    ]
    list_filter = [
        'sms_enabled', 'ivr_enabled', 'ussd_enabled', 'email_enabled',
        'mutation_alerts', 'blocking_alerts', 'verification_alerts',
        'security_alerts', 'system_alerts', 'preferred_language',
        'weekend_alerts', 'created_at'
    ]
    search_fields = [
        'user__first_name', 'user__last_name', 'user__mobile_number'
    ]
    ordering = ['-created_at']
    readonly_fields = [
        'created_at', 'updated_at'
    ]
    
    fieldsets = (
        (_('User Information'), {
            'fields': ('user',)
        }),
        (_('Channel Preferences'), {
            'fields': (
                'sms_enabled', 'ivr_enabled', 'ussd_enabled', 'email_enabled'
            )
        }),
        (_('Category Preferences'), {
            'fields': (
                'mutation_alerts', 'blocking_alerts', 'verification_alerts',
                'security_alerts', 'system_alerts'
            )
        }),
        (_('Timing Preferences'), {
            'fields': (
                'quiet_hours_start', 'quiet_hours_end', 'weekend_alerts'
            )
        }),
        (_('Language & Interface'), {
            'fields': (
                'preferred_language', 'use_ivr_for_complex_alerts',
                'ussd_menu_preference'
            )
        }),
        (_('Audit'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(AlertQueue)
class AlertQueueAdmin(admin.ModelAdmin):
    """Alert Queue admin"""
    list_display = [
        'alert_type', 'priority', 'recipient_mobile', 'processing_status',
        'attempt_count', 'scheduled_at', 'created_at'
    ]
    list_filter = [
        'alert_type', 'priority', 'processing_status',
        'scheduled_at', 'created_at'
    ]
    search_fields = [
        'recipient_mobile', 'message_content', 'related_object_id'
    ]
    ordering = ['priority', 'scheduled_at', 'created_at']
    readonly_fields = [
        'id', 'alert_type', 'priority', 'recipient_mobile',
        'recipient_user', 'message_content', 'template_variables',
        'scheduled_at', 'max_attempts', 'processing_status',
        'attempt_count', 'last_attempt_at', 'next_attempt_at',
        'last_error', 'error_details', 'related_object_type',
        'related_object_id', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        (_('Alert Information'), {
            'fields': (
                'alert_type', 'priority', 'recipient_mobile',
                'recipient_user', 'message_content', 'template_variables'
            )
        }),
        (_('Scheduling'), {
            'fields': (
                'scheduled_at', 'max_attempts'
            )
        }),
        (_('Processing Status'), {
            'fields': (
                'processing_status', 'attempt_count', 'last_attempt_at',
                'next_attempt_at', 'last_error', 'error_details'
            )
        }),
        (_('Context'), {
            'fields': (
                'related_object_type', 'related_object_id'
            ),
            'classes': ('collapse',)
        }),
        (_('Audit'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('recipient_user')


@admin.register(DeliveryReport)
class DeliveryReportAdmin(admin.ModelAdmin):
    """Delivery Report admin"""
    list_display = [
        'gateway_name', 'gateway_message_id', 'delivery_status',
        'delivery_code', 'report_timestamp'
    ]
    list_filter = [
        'gateway_name', 'delivery_status', 'delivery_code',
        'report_timestamp'
    ]
    search_fields = [
        'gateway_name', 'gateway_message_id', 'gateway_response_id',
        'delivery_message'
    ]
    ordering = ['-report_timestamp']
    readonly_fields = [
        'id', 'gateway_name', 'gateway_message_id', 'gateway_response_id',
        'delivery_status', 'delivery_code', 'delivery_message',
        'sent_timestamp', 'delivered_timestamp', 'report_timestamp',
        'alert_log', 'raw_response'
    ]
    
    fieldsets = (
        (_('Gateway Information'), {
            'fields': (
                'gateway_name', 'gateway_message_id', 'gateway_response_id'
            )
        }),
        (_('Delivery Status'), {
            'fields': (
                'delivery_status', 'delivery_code', 'delivery_message',
                'sent_timestamp', 'delivered_timestamp', 'report_timestamp'
            )
        }),
        (_('Related Alert'), {
            'fields': ('alert_log',)
        }),
        (_('Technical Details'), {
            'fields': ('raw_response',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('alert_log')
