"""
Alert and Notification Models for ILRS
Handles SMS, IVR, USSD communications for feature phone users
"""

import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
# Temporarily comment out PostgreSQL-specific imports for MySQL compatibility
# from django.contrib.postgres.fields import ArrayField

from apps.authentication.models import User


class AlertTemplate(models.Model):
    """
    Template for different types of alerts
    """
    name = models.CharField(max_length=100, unique=True)
    alert_type = models.CharField(
        max_length=20,
        choices=[
            ('SMS', 'SMS'),
            ('IVR', 'IVR'),
            ('USSD', 'USSD'),
            ('EMAIL', 'Email'),
        ]
    )
    
    # Template content
    template_content = models.TextField()
    template_language = models.CharField(
        max_length=10,
        choices=[
            ('EN', 'English'),
            ('HI', 'Hindi'),
            ('TE', 'Telugu'),
            ('TA', 'Tamil'),
            ('KN', 'Kannada'),
            ('ML', 'Malayalam'),
        ],
        default='EN'
    )
    
    # Template variables (JSON format)
    variables = models.JSONField(default=dict, help_text="Variables that can be substituted in template")
    
    # Metadata
    description = models.TextField()
    is_active = models.BooleanField(default=True)
    
    # Audit
    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='created_alert_templates'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'alert_templates'
        verbose_name = _('Alert Template')
        verbose_name_plural = _('Alert Templates')
        unique_together = ['name', 'template_language']
        ordering = ['alert_type', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.alert_type} - {self.template_language})"


class AlertLog(models.Model):
    """
    Log of all alerts sent through the system
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Recipient information
    recipient = models.ForeignKey(User, on_delete=models.PROTECT, related_name='received_alerts')
    recipient_mobile = models.CharField(max_length=15)
    
    # Alert details
    alert_type = models.CharField(
        max_length=20,
        choices=[
            ('SMS', 'SMS'),
            ('IVR', 'IVR'),
            ('USSD', 'USSD'),
            ('EMAIL', 'Email'),
        ]
    )
    alert_category = models.CharField(
        max_length=30,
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
        ]
    )
    
    # Content
    subject = models.CharField(max_length=200, null=True, blank=True)
    message_content = models.TextField()
    
    # Delivery status
    delivery_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('SENT', 'Sent'),
            ('DELIVERED', 'Delivered'),
            ('FAILED', 'Failed'),
            ('BOUNCED', 'Bounced'),
        ],
        default='PENDING'
    )
    
    # Gateway response
    gateway_message_id = models.CharField(max_length=100, null=True, blank=True)
    gateway_response = models.TextField(null=True, blank=True)
    delivery_timestamp = models.DateTimeField(null=True, blank=True)
    
    # Retry information
    retry_count = models.PositiveIntegerField(default=0)
    max_retries = models.PositiveIntegerField(default=3)
    next_retry_at = models.DateTimeField(null=True, blank=True)
    
    # Context information
    related_object_type = models.CharField(max_length=50, null=True, blank=True)
    related_object_id = models.CharField(max_length=100, null=True, blank=True)
    context_data = models.JSONField(default=dict)
    
    # Audit
    sent_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='sent_alerts',
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'alert_logs'
        verbose_name = _('Alert Log')
        verbose_name_plural = _('Alert Logs')
        indexes = [
            models.Index(fields=['recipient', 'created_at']),
            models.Index(fields=['alert_type', 'delivery_status']),
            models.Index(fields=['alert_category', 'created_at']),
            models.Index(fields=['delivery_status', 'next_retry_at']),
            models.Index(fields=['related_object_type', 'related_object_id']),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.alert_type} to {self.recipient_mobile} - {self.delivery_status}"


class IVRSession(models.Model):
    """
    IVR session logs for feature phone users
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.CharField(max_length=100, unique=True, db_index=True)
    
    # User information
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='ivr_sessions')
    mobile_number = models.CharField(max_length=15)
    
    # IVR flow information
    ivr_flow_id = models.CharField(max_length=50)
    current_step = models.CharField(max_length=50, default='START')
    flow_variables = models.JSONField(default=dict)
    
    # Session status
    session_status = models.CharField(
        max_length=20,
        choices=[
            ('INITIATED', 'Initiated'),
            ('ACTIVE', 'Active'),
            ('COMPLETED', 'Completed'),
            ('ABANDONED', 'Abandoned'),
            ('FAILED', 'Failed'),
        ],
        default='INITIATED'
    )
    
    # Call details
    call_duration = models.PositiveIntegerField(null=True, blank=True)  # in seconds
    call_start_time = models.DateTimeField()
    call_end_time = models.DateTimeField(null=True, blank=True)
    
    # User responses (temporarily using JSON field for MySQL compatibility)
    # dtmf_inputs = ArrayField(
    #     models.CharField(max_length=10),
    #     default=list,
    #     blank=True
    # )
    dtmf_inputs = models.JSONField(default=list, blank=True)
    voice_recordings = models.JSONField(default=list)  # List of recording URLs
    
    # Final outcome
    final_response = models.CharField(max_length=100, null=True, blank=True)
    outcome_data = models.JSONField(default=dict)
    
    # Technical details
    gateway_session_id = models.CharField(max_length=100, null=True, blank=True)
    gateway_response = models.JSONField(default=dict)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ivr_sessions'
        verbose_name = _('IVR Session')
        verbose_name_plural = _('IVR Sessions')
        indexes = [
            models.Index(fields=['session_id']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['mobile_number', 'session_status']),
            models.Index(fields=['ivr_flow_id', 'session_status']),
            models.Index(fields=['call_start_time']),
        ]
        ordering = ['-call_start_time']
    
    def __str__(self):
        return f"IVR Session {self.session_id} - {self.mobile_number}"


class USSDSession(models.Model):
    """
    USSD session logs for feature phone users
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.CharField(max_length=100, unique=True, db_index=True)
    
    # User information
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='ussd_sessions')
    mobile_number = models.CharField(max_length=15)
    
    # USSD session information
    ussd_service_code = models.CharField(max_length=20)
    current_menu = models.CharField(max_length=50, default='MAIN')
    # menu_history = ArrayField(
    #     models.CharField(max_length=50),
    #     default=list,
    #     blank=True
    # )
    menu_history = models.JSONField(default=list, blank=True)
    session_variables = models.JSONField(default=dict)
    
    # Session status
    session_status = models.CharField(
        max_length=20,
        choices=[
            ('INITIATED', 'Initiated'),
            ('ACTIVE', 'Active'),
            ('COMPLETED', 'Completed'),
            ('TIMEOUT', 'Timeout'),
            ('ABANDONED', 'Abandoned'),
        ],
        default='INITIATED'
    )
    
    # Session timing
    session_start_time = models.DateTimeField()
    session_end_time = models.DateTimeField(null=True, blank=True)
    last_activity_time = models.DateTimeField()
    
    # User inputs (temporarily using JSON field for MySQL compatibility)
    # user_inputs = ArrayField(
    #     models.CharField(max_length=100),
    #     default=list,
    #     blank=True
    # )
    user_inputs = models.JSONField(default=list, blank=True)
    
    # Final outcome
    final_action = models.CharField(max_length=100, null=True, blank=True)
    outcome_data = models.JSONField(default=dict)
    
    # Technical details
    gateway_session_id = models.CharField(max_length=100, null=True, blank=True)
    gateway_response = models.JSONField(default=dict)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ussd_sessions'
        verbose_name = _('USSD Session')
        verbose_name_plural = _('USSD Sessions')
        indexes = [
            models.Index(fields=['session_id']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['mobile_number', 'session_status']),
            models.Index(fields=['ussd_service_code', 'session_status']),
            models.Index(fields=['session_start_time']),
        ]
        ordering = ['-session_start_time']
    
    def __str__(self):
        return f"USSD Session {self.session_id} - {self.mobile_number}"


class NotificationPreference(models.Model):
    """
    User notification preferences
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='notification_preferences')
    
    # Channel preferences
    sms_enabled = models.BooleanField(default=True)
    ivr_enabled = models.BooleanField(default=True)
    ussd_enabled = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=False)
    
    # Category preferences
    mutation_alerts = models.BooleanField(default=True)
    blocking_alerts = models.BooleanField(default=True)
    verification_alerts = models.BooleanField(default=True)
    security_alerts = models.BooleanField(default=True)
    system_alerts = models.BooleanField(default=False)
    
    # Timing preferences
    quiet_hours_start = models.TimeField(null=True, blank=True)
    quiet_hours_end = models.TimeField(null=True, blank=True)
    weekend_alerts = models.BooleanField(default=True)
    
    # Language preference
    preferred_language = models.CharField(
        max_length=10,
        choices=[
            ('EN', 'English'),
            ('HI', 'Hindi'),
            ('TE', 'Telugu'),
            ('TA', 'Tamil'),
            ('KN', 'Kannada'),
            ('ML', 'Malayalam'),
        ],
        default='EN'
    )
    
    # Feature phone specific settings
    use_ivr_for_complex_alerts = models.BooleanField(default=True)
    ussd_menu_preference = models.CharField(
        max_length=20,
        choices=[
            ('SIMPLE', 'Simple'),
            ('DETAILED', 'Detailed'),
            ('MINIMAL', 'Minimal'),
        ],
        default='SIMPLE'
    )
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'notification_preferences'
        verbose_name = _('Notification Preference')
        verbose_name_plural = _('Notification Preferences')
    
    def __str__(self):
        return f"Preferences for {self.user.get_full_name()}"


class AlertQueue(models.Model):
    """
    Queue for managing alert delivery with priorities
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Alert details
    alert_type = models.CharField(
        max_length=20,
        choices=[
            ('SMS', 'SMS'),
            ('IVR', 'IVR'),
            ('USSD', 'USSD'),
            ('EMAIL', 'Email'),
        ]
    )
    priority = models.CharField(
        max_length=10,
        choices=[
            ('LOW', 'Low'),
            ('NORMAL', 'Normal'),
            ('HIGH', 'High'),
            ('URGENT', 'Urgent'),
            ('EMERGENCY', 'Emergency'),
        ],
        default='NORMAL'
    )
    
    # Recipient
    recipient_mobile = models.CharField(max_length=15)
    recipient_user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='queued_alerts',
        null=True,
        blank=True
    )
    
    # Content
    message_content = models.TextField()
    template_variables = models.JSONField(default=dict)
    
    # Scheduling
    scheduled_at = models.DateTimeField(null=True, blank=True)
    max_attempts = models.PositiveIntegerField(default=3)
    
    # Processing status
    processing_status = models.CharField(
        max_length=20,
        choices=[
            ('QUEUED', 'Queued'),
            ('PROCESSING', 'Processing'),
            ('SENT', 'Sent'),
            ('FAILED', 'Failed'),
            ('CANCELLED', 'Cancelled'),
        ],
        default='QUEUED'
    )
    
    attempt_count = models.PositiveIntegerField(default=0)
    last_attempt_at = models.DateTimeField(null=True, blank=True)
    next_attempt_at = models.DateTimeField(null=True, blank=True)
    
    # Error information
    last_error = models.TextField(null=True, blank=True)
    error_details = models.JSONField(default=dict)
    
    # Context
    related_object_type = models.CharField(max_length=50, null=True, blank=True)
    related_object_id = models.CharField(max_length=100, null=True, blank=True)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'alert_queue'
        verbose_name = _('Alert Queue')
        verbose_name_plural = _('Alert Queue')
        indexes = [
            models.Index(fields=['priority', 'processing_status', 'scheduled_at']),
            models.Index(fields=['processing_status', 'next_attempt_at']),
            models.Index(fields=['recipient_mobile', 'processing_status']),
            models.Index(fields=['related_object_type', 'related_object_id']),
        ]
        ordering = ['priority', 'scheduled_at', 'created_at']
    
    def __str__(self):
        return f"{self.alert_type} to {self.recipient_mobile} - {self.processing_status}"


class DeliveryReport(models.Model):
    """
    Delivery reports from gateways
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Gateway information
    gateway_name = models.CharField(max_length=50)
    gateway_message_id = models.CharField(max_length=100)
    gateway_response_id = models.CharField(max_length=100, null=True, blank=True)
    
    # Delivery status
    delivery_status = models.CharField(max_length=20)
    delivery_code = models.CharField(max_length=20, null=True, blank=True)
    delivery_message = models.TextField(null=True, blank=True)
    
    # Timing
    sent_timestamp = models.DateTimeField()
    delivered_timestamp = models.DateTimeField(null=True, blank=True)
    report_timestamp = models.DateTimeField(auto_now_add=True)
    
    # Related alert
    alert_log = models.ForeignKey(
        AlertLog,
        on_delete=models.CASCADE,
        related_name='delivery_reports',
        null=True,
        blank=True
    )
    
    # Technical details
    raw_response = models.JSONField(default=dict)
    
    class Meta:
        db_table = 'delivery_reports'
        verbose_name = _('Delivery Report')
        verbose_name_plural = _('Delivery Reports')
        indexes = [
            models.Index(fields=['gateway_name', 'gateway_message_id']),
            models.Index(fields=['delivery_status', 'report_timestamp']),
            models.Index(fields=['alert_log']),
        ]
        ordering = ['-report_timestamp']
    
    def __str__(self):
        return f"Delivery Report {self.gateway_message_id} - {self.delivery_status}"
