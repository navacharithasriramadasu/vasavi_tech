"""
Admin configuration for AI Engine app
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.db.models import Count, Avg
from .models import (
    FraudRiskAssessment, DocumentAnalysis, AnomalyDetection,
    PredictionModel, ModelPrediction, LearningFeedback
)


@admin.register(FraudRiskAssessment)
class FraudRiskAssessmentAdmin(admin.ModelAdmin):
    """Fraud Risk Assessment admin"""
    list_display = [
        'id', 'assessment_type', 'related_object_type', 'related_object_id',
        'overall_risk_score', 'risk_level', 'ai_recommendation',
        'human_review_required', 'created_at'
    ]
    list_filter = [
        'assessment_type', 'risk_level', 'ai_recommendation',
        'human_review_required', 'created_at'
    ]
    search_fields = [
        'related_object_id', 'explanation', 'recommendation_reason'
    ]
    ordering = ['-created_at']
    readonly_fields = [
        'id', 'assessment_type', 'related_object_type', 'related_object_id',
        'overall_risk_score', 'risk_factors', 'model_version',
        'confidence_score', 'ai_recommendation', 'recommendation_reason',
        'explanation', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        (_('Assessment Details'), {
            'fields': (
                'assessment_type', 'related_object_type', 'related_object_id'
            )
        }),
        (_('Risk Analysis'), {
            'fields': (
                'overall_risk_score', 'risk_level', 'risk_factors',
                'model_version', 'confidence_score'
            )
        }),
        (_('Recommendation'), {
            'fields': (
                'ai_recommendation', 'recommendation_reason', 'explanation'
            )
        }),
        (_('Review'), {
            'fields': (
                'human_review_required', 'reviewed_by', 'review_date',
                'review_comments'
            )
        }),
        (_('Audit'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('reviewed_by')


@admin.register(DocumentAnalysis)
class DocumentAnalysisAdmin(admin.ModelAdmin):
    """Document Analysis admin"""
    list_display = [
        'id', 'document_type', 'file_hash', 'is_fake_suspected',
        'fake_probability', 'human_verified', 'verification_result',
        'created_at'
    ]
    list_filter = [
        'document_type', 'is_fake_suspected', 'human_verified',
        'verification_result', 'created_at'
    ]
    search_fields = [
        'file_hash', 'extracted_text', 'verification_comments'
    ]
    ordering = ['-created_at']
    readonly_fields = [
        'id', 'document_type', 'document_file', 'file_hash',
        'file_size', 'extracted_text', 'ocr_confidence',
        'is_fake_suspected', 'fake_probability', 'font_analysis',
        'seal_analysis', 'signature_analysis', 'paper_quality_analysis',
        'model_version', 'analysis_confidence', 'anomalies_detected',
        'suspicious_elements', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        (_('Document Information'), {
            'fields': (
                'document_type', 'document_file', 'file_hash', 'file_size'
            )
        }),
        (_('OCR Results'), {
            'fields': (
                'extracted_text', 'ocr_confidence'
            )
        }),
        (_('Fake Detection'), {
            'fields': (
                'is_fake_suspected', 'fake_probability',
                'font_analysis', 'seal_analysis', 'signature_analysis',
                'paper_quality_analysis', 'model_version', 'analysis_confidence'
            )
        }),
        (_('Findings'), {
            'fields': (
                'anomalies_detected', 'suspicious_elements'
            )
        }),
        (_('Verification'), {
            'fields': (
                'human_verified', 'verified_by', 'verification_date',
                'verification_result', 'verification_comments'
            )
        }),
        (_('Audit'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('verified_by')


@admin.register(AnomalyDetection)
class AnomalyDetectionAdmin(admin.ModelAdmin):
    """Anomaly Detection admin"""
    list_display = [
        'id', 'anomaly_type', 'related_user', 'related_land_parcel',
        'severity_level', 'status', 'deviation_score', 'created_at'
    ]
    list_filter = [
        'anomaly_type', 'severity_level', 'status', 'detection_method',
        'created_at'
    ]
    search_fields = [
        'anomaly_data', 'investigation_result', 'resolution_details'
    ]
    ordering = ['-created_at']
    readonly_fields = [
        'id', 'anomaly_type', 'related_user', 'related_land_parcel',
        'anomaly_data', 'baseline_data', 'deviation_score',
        'severity_level', 'detection_method', 'model_version',
        'confidence_score', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        (_('Anomaly Details'), {
            'fields': (
                'anomaly_type', 'related_user', 'related_land_parcel',
                'anomaly_data', 'baseline_data', 'deviation_score'
            )
        }),
        (_('Classification'), {
            'fields': (
                'severity_level', 'detection_method', 'model_version',
                'confidence_score'
            )
        }),
        (_('Status'), {
            'fields': (
                'status', 'investigated_by', 'investigation_date',
                'investigation_result', 'resolution_date', 'resolution_details'
            )
        }),
        (_('Audit'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'related_user', 'related_land_parcel', 'investigated_by'
        )


@admin.register(PredictionModel)
class PredictionModelAdmin(admin.ModelAdmin):
    """Prediction Model admin"""
    list_display = [
        'model_name', 'model_type', 'model_version', 'is_active',
        'is_production', 'accuracy_score', 'created_at'
    ]
    list_filter = [
        'model_type', 'is_active', 'is_production', 'created_at'
    ]
    search_fields = [
        'model_name', 'description', 'model_version'
    ]
    ordering = ['-created_at']
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'deployed_at', 'deployed_by'
    ]
    
    fieldsets = (
        (_('Model Information'), {
            'fields': (
                'model_name', 'model_type', 'model_version', 'description',
                'training_data_period'
            )
        }),
        (_('Performance Metrics'), {
            'fields': (
                'accuracy_score', 'precision_score', 'recall_score',
                'f1_score'
            )
        }),
        (_('Files'), {
            'fields': (
                'model_file', 'config_file'
            )
        }),
        (_('Status'), {
            'fields': (
                'is_active', 'is_production', 'deployed_at', 'deployed_by'
            )
        }),
        (_('Audit'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('deployed_by')


@admin.register(ModelPrediction)
class ModelPredictionAdmin(admin.ModelAdmin):
    """Model Prediction admin"""
    list_display = [
        'id', 'model', 'prediction_type', 'confidence_score',
        'prediction_correct', 'related_user', 'created_at'
    ]
    list_filter = [
        'model', 'prediction_type', 'prediction_correct', 'created_at'
    ]
    search_fields = [
        'prediction_result', 'context_data', 'actual_outcome'
    ]
    ordering = ['-created_at']
    readonly_fields = [
        'id', 'model', 'prediction_type', 'input_data',
        'prediction_result', 'confidence_score', 'related_user',
        'related_land_parcel', 'context_data', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        (_('Prediction Details'), {
            'fields': (
                'model', 'prediction_type', 'input_data',
                'prediction_result', 'confidence_score'
            )
        }),
        (_('Related Entities'), {
            'fields': (
                'related_user', 'related_land_parcel'
            )
        }),
        (_('Context'), {
            'fields': ('context_data',)
        }),
        (_('Performance'), {
            'fields': (
                'prediction_correct', 'actual_outcome'
            )
        }),
        (_('Audit'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'model', 'related_user', 'related_land_parcel'
        )


@admin.register(LearningFeedback)
class LearningFeedbackAdmin(admin.ModelAdmin):
    """Learning Feedback admin"""
    list_display = [
        'id', 'prediction', 'feedback_type', 'confidence_rating',
        'feedback_provider', 'incorporated_in_training', 'created_at'
    ]
    list_filter = [
        'feedback_type', 'confidence_rating', 'incorporated_in_training',
        'created_at'
    ]
    search_fields = [
        'human_assessment', 'corrected_label', 'feedback_provider__first_name',
        'feedback_provider__last_name', 'investigation_result'
    ]
    ordering = ['-created_at']
    readonly_fields = [
        'id', 'prediction', 'feedback_provider', 'created_at', 'updated_at',
        'reviewed_by', 'review_date'
    ]
    
    fieldsets = (
        (_('Feedback Details'), {
            'fields': (
                'prediction', 'feedback_type', 'human_assessment',
                'confidence_rating', 'corrected_label'
            )
        }),
        (_('Provider'), {
            'fields': ('feedback_provider',)
        }),
        (_('Review'), {
            'fields': (
                'reviewed_by', 'review_date', 'incorporated_in_training'
            )
        }),
        (_('Audit'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'prediction', 'feedback_provider', 'reviewed_by'
        )
