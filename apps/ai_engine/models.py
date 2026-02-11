"""
AI Engine Models for ILRS
Handles fraud risk assessment, document analysis, and AI predictions
"""

import uuid
from decimal import Decimal
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.authentication.models import User
from apps.land_registry.models import LandParcel


class FraudRiskAssessment(models.Model):
    """
    AI-powered fraud risk assessment for land transactions
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Assessment details
    assessment_type = models.CharField(
        max_length=30,
        choices=[
            ('MUTATION', 'Mutation Request'),
            ('BLOCKING', 'Blocking Request'),
            ('DIGITIZATION', 'Digitization Request'),
            ('OWNERSHIP_CHANGE', 'Ownership Change'),
        ]
    )
    
    # Related objects
    related_object_type = models.CharField(max_length=50)
    related_object_id = models.CharField(max_length=100)
    
    # Risk scores
    overall_risk_score = models.DecimalField(
        max_digits=5, 
        decimal_places=2,
        help_text="Risk score from 0 to 100"
    )
    risk_level = models.CharField(
        max_length=20,
        choices=[
            ('LOW', 'Low Risk'),
            ('MEDIUM', 'Medium Risk'),
            ('HIGH', 'High Risk'),
            ('CRITICAL', 'Critical Risk'),
        ]
    )
    
    # Risk factors (JSON format)
    risk_factors = models.JSONField(
        default=dict,
        help_text="Detailed breakdown of risk factors"
    )
    
    # AI model information
    model_version = models.CharField(max_length=20)
    confidence_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="AI model confidence in prediction"
    )
    
    # Recommendations
    ai_recommendation = models.CharField(
        max_length=20,
        choices=[
            ('APPROVE', 'Approve'),
            ('REVIEW', 'Review'),
            ('INVESTIGATE', 'Investigate'),
            ('REJECT', 'Reject'),
            ('ESCALATE', 'Escalate'),
        ]
    )
    recommendation_reason = models.TextField()
    
    # Human-readable explanation
    explanation = models.TextField(
        help_text="Human-readable explanation of risk assessment"
    )
    
    # Review status
    human_review_required = models.BooleanField(default=True)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_risk_assessments'
    )
    review_date = models.DateTimeField(null=True, blank=True)
    review_comments = models.TextField(null=True, blank=True)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'fraud_risk_assessments'
        verbose_name = _('Fraud Risk Assessment')
        verbose_name_plural = _('Fraud Risk Assessments')
        indexes = [
            models.Index(fields=['related_object_type', 'related_object_id']),
            models.Index(fields=['assessment_type']),
            models.Index(fields=['risk_level']),
            models.Index(fields=['overall_risk_score']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Risk Assessment {self.id} - {self.risk_level} ({self.overall_risk_score})"


class DocumentAnalysis(models.Model):
    """
    AI-powered document analysis and fake detection
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Document details
    document_type = models.CharField(
        max_length=30,
        choices=[
            ('SALE_DEED', 'Sale Deed'),
            ('GIFT_DEED', 'Gift Deed'),
            ('INHERITANCE_CERT', 'Inheritance Certificate'),
            ('COURT_ORDER', 'Court Order'),
            ('MUTATION_ORDER', 'Mutation Order'),
            ('ENCUMBRANCE_CERT', 'Encumbrance Certificate'),
            ('LAND_TAX_RECEIPT', 'Land Tax Receipt'),
            ('SURVEY_MAP', 'Survey Map'),
            ('KHATA_CERT', 'Khata Certificate'),
            ('OTHER', 'Other'),
        ]
    )
    
    # File information
    document_file = models.FileField(upload_to='document_analysis/')
    file_hash = models.CharField(max_length=64, unique=True)
    file_size = models.BigIntegerField()
    
    # OCR results
    extracted_text = models.TextField(null=True, blank=True)
    ocr_confidence = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )
    
    # Fake detection results
    is_fake_suspected = models.BooleanField(default=False)
    fake_probability = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00
    )
    
    # Analysis details
    font_analysis = models.JSONField(default=dict)
    seal_analysis = models.JSONField(default=dict)
    signature_analysis = models.JSONField(default=dict)
    paper_quality_analysis = models.JSONField(default=dict)
    
    # AI model information
    model_version = models.CharField(max_length=20)
    analysis_confidence = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )
    
    # Findings
    anomalies_detected = models.JSONField(default=list)
    suspicious_elements = models.JSONField(default=list)
    
    # Human review
    human_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='document_analyses',
        related_query_name='document_analyses'
    )
    verification_date = models.DateTimeField(null=True, blank=True)
    verification_result = models.CharField(
        max_length=20,
        choices=[
            ('AUTHENTIC', 'Authentic'),
            ('SUSPICIOUS', 'Suspicious'),
            ('FAKE', 'Fake'),
            ('UNCLEAR', 'Unclear'),
        ],
        null=True,
        blank=True
    )
    verification_comments = models.TextField(null=True, blank=True)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'document_analysis'
        verbose_name = _('Document Analysis')
        verbose_name_plural = _('Document Analyses')
        indexes = [
            models.Index(fields=['document_type']),
            models.Index(fields=['is_fake_suspected']),
            models.Index(fields=['fake_probability']),
            models.Index(fields=['human_verified']),
            models.Index(fields=['file_hash']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Document Analysis {self.id} - {self.document_type} ({'FAKE' if self.is_fake_suspected else 'AUTHENTIC'})"


class AnomalyDetection(models.Model):
    """
    Anomaly detection for unusual patterns in land registry operations
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Anomaly details
    anomaly_type = models.CharField(
        max_length=30,
        choices=[
            ('FREQUENT_MUTATIONS', 'Frequent Mutations'),
            ('ABNORMAL_VALUE', 'Abnormal Land Value'),
            ('OFFICER_BEHAVIOR', 'Officer Behavior Anomaly'),
            ('GEOGRAPHIC_ANOMALY', 'Geographic Anomaly'),
            ('TIME_PATTERN', 'Time Pattern Anomaly'),
            ('OWNERSHIP_PATTERN', 'Ownership Pattern Anomaly'),
            ('DOCUMENT_PATTERN', 'Document Pattern Anomaly'),
        ]
    )
    
    # Related entities
    related_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='anomalies',
        null=True,
        blank=True
    )
    related_land_parcel = models.ForeignKey(
        LandParcel,
        on_delete=models.CASCADE,
        related_name='anomalies',
        null=True,
        blank=True
    )
    
    # Anomaly data
    anomaly_data = models.JSONField(default=dict)
    baseline_data = models.JSONField(default=dict)
    deviation_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text="How much this deviates from normal patterns"
    )
    
    # Severity
    severity_level = models.CharField(
        max_length=20,
        choices=[
            ('LOW', 'Low'),
            ('MEDIUM', 'Medium'),
            ('HIGH', 'High'),
            ('CRITICAL', 'Critical'),
        ]
    )
    
    # Detection information
    detection_method = models.CharField(
        max_length=30,
        choices=[
            ('STATISTICAL', 'Statistical Analysis'),
            ('ML_MODEL', 'Machine Learning Model'),
            ('RULE_BASED', 'Rule-based Detection'),
            ('PATTERN_MATCHING', 'Pattern Matching'),
        ]
    )
    
    model_version = models.CharField(max_length=20)
    confidence_score = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('DETECTED', 'Detected'),
            ('UNDER_REVIEW', 'Under Review'),
            ('CONFIRMED', 'Confirmed'),
            ('FALSE_POSITIVE', 'False Positive'),
            ('RESOLVED', 'Resolved'),
        ],
        default='DETECTED'
    )
    
    # Investigation
    investigated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='investigated_anomalies'
    )
    investigation_date = models.DateTimeField(null=True, blank=True)
    investigation_result = models.TextField(null=True, blank=True)
    
    # Resolution
    resolution_date = models.DateTimeField(null=True, blank=True)
    resolution_details = models.TextField(null=True, blank=True)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'anomaly_detections'
        verbose_name = _('Anomaly Detection')
        verbose_name_plural = _('Anomaly Detections')
        indexes = [
            models.Index(fields=['anomaly_type']),
            models.Index(fields=['severity_level']),
            models.Index(fields=['status']),
            models.Index(fields=['related_user']),
            models.Index(fields=['related_land_parcel']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Anomaly {self.id} - {self.anomaly_type} ({self.severity_level})"


class PredictionModel(models.Model):
    """
    AI/ML model metadata and versioning
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Model information
    model_name = models.CharField(max_length=100)
    model_type = models.CharField(
        max_length=30,
        choices=[
            ('FRAUD_DETECTION', 'Fraud Detection'),
            ('FAKE_DOCUMENT', 'Fake Document Detection'),
            ('ANOMALY_DETECTION', 'Anomaly Detection'),
            ('LAND_VALUATION', 'Land Valuation'),
            ('RISK_ASSESSMENT', 'Risk Assessment'),
        ]
    )
    model_version = models.CharField(max_length=20)
    
    # Model metadata
    description = models.TextField()
    training_data_period = models.CharField(max_length=100)
    accuracy_score = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        null=True,
        blank=True
    )
    precision_score = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        null=True,
        blank=True
    )
    recall_score = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        null=True,
        blank=True
    )
    f1_score = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        null=True,
        blank=True
    )
    
    # Model files
    model_file = models.FileField(
        upload_to='ai_models/',
        null=True,
        blank=True
    )
    config_file = models.FileField(
        upload_to='ai_model_configs/',
        null=True,
        blank=True
    )
    
    # Status
    is_active = models.BooleanField(default=False)
    is_production = models.BooleanField(default=False)
    
    # Deployment
    deployed_at = models.DateTimeField(null=True, blank=True)
    deployed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='deployed_models'
    )
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'prediction_models'
        verbose_name = _('Prediction Model')
        verbose_name_plural = _('Prediction Models')
        unique_together = ['model_name', 'model_version']
        indexes = [
            models.Index(fields=['model_type']),
            models.Index(fields=['is_active']),
            models.Index(fields=['is_production']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.model_name} v{self.model_version} ({'ACTIVE' if self.is_active else 'INACTIVE'})"


class ModelPrediction(models.Model):
    """
    Individual predictions made by AI models
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Model information
    model = models.ForeignKey(
        PredictionModel,
        on_delete=models.PROTECT,
        related_name='predictions'
    )
    
    # Prediction details
    prediction_type = models.CharField(max_length=50)
    input_data = models.JSONField(default=dict)
    prediction_result = models.JSONField(default=dict)
    confidence_score = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )
    
    # Related entities
    related_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='predictions',
        null=True,
        blank=True
    )
    related_land_parcel = models.ForeignKey(
        LandParcel,
        on_delete=models.CASCADE,
        related_name='predictions',
        null=True,
        blank=True
    )
    
    # Context
    context_data = models.JSONField(default=dict)
    
    # Performance tracking
    prediction_correct = models.BooleanField(null=True, blank=True)
    actual_outcome = models.JSONField(default=dict, null=True, blank=True)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'model_predictions'
        verbose_name = _('Model Prediction')
        verbose_name_plural = _('Model Predictions')
        indexes = [
            models.Index(fields=['model']),
            models.Index(fields=['prediction_type']),
            models.Index(fields=['related_user']),
            models.Index(fields=['related_land_parcel']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Prediction {self.id} - {self.model.model_name} ({self.prediction_type})"


class LearningFeedback(models.Model):
    """
    Human feedback for improving AI models
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Related prediction
    prediction = models.ForeignKey(
        ModelPrediction,
        on_delete=models.CASCADE,
        related_name='feedback'
    )
    
    # Feedback details
    feedback_type = models.CharField(
        max_length=20,
        choices=[
            ('CORRECTION', 'Correction'),
            ('CONFIRMATION', 'Confirmation'),
            ('REJECTION', 'Rejection'),
            ('IMPROVEMENT', 'Improvement Suggestion'),
        ]
    )
    
    human_assessment = models.TextField()
    corrected_label = models.CharField(max_length=100, null=True, blank=True)
    confidence_rating = models.IntegerField(
        choices=[(i, i) for i in range(1, 6)],
        help_text="Human confidence in their assessment (1-5)"
    )
    
    # Feedback provider
    feedback_provider = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='provided_feedback'
    )
    
    # Review status
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_feedback'
    )
    review_date = models.DateTimeField(null=True, blank=True)
    incorporated_in_training = models.BooleanField(default=False)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'learning_feedback'
        verbose_name = _('Learning Feedback')
        verbose_name_plural = _('Learning Feedback')
        indexes = [
            models.Index(fields=['prediction']),
            models.Index(fields=['feedback_type']),
            models.Index(fields=['feedback_provider']),
            models.Index(fields=['incorporated_in_training']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Feedback {self.id} - {self.feedback_type} by {self.feedback_provider.get_full_name()}"
