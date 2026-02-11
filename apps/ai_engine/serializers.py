"""
Serializers for AI Engine app
"""

from rest_framework import serializers
from .models import (
    FraudRiskAssessment, DocumentAnalysis, AnomalyDetection,
    PredictionModel, ModelPrediction, LearningFeedback
)
from apps.authentication.serializers import UserSerializer


class FraudRiskAssessmentSerializer(serializers.ModelSerializer):
    """Serializer for Fraud Risk Assessment"""
    reviewed_by_name = serializers.CharField(source='reviewed_by.get_full_name', read_only=True)
    
    class Meta:
        model = FraudRiskAssessment
        fields = [
            'id', 'assessment_type', 'related_object_type', 'related_object_id',
            'overall_risk_score', 'risk_level', 'risk_factors',
            'model_version', 'confidence_score', 'ai_recommendation',
            'recommendation_reason', 'explanation', 'human_review_required',
            'reviewed_by', 'reviewed_by_name', 'review_date', 'review_comments',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'reviewed_by', 'review_date'
        ]


class DocumentAnalysisSerializer(serializers.ModelSerializer):
    """Serializer for Document Analysis"""
    verified_by_name = serializers.CharField(source='verified_by.get_full_name', read_only=True)
    file_size_display = serializers.SerializerMethodField()
    
    class Meta:
        model = DocumentAnalysis
        fields = [
            'id', 'document_type', 'document_file', 'file_hash',
            'file_size', 'file_size_display', 'extracted_text',
            'ocr_confidence', 'is_fake_suspected', 'fake_probability',
            'font_analysis', 'seal_analysis', 'signature_analysis',
            'paper_quality_analysis', 'model_version', 'analysis_confidence',
            'anomalies_detected', 'suspicious_elements', 'human_verified',
            'verified_by', 'verified_by_name', 'verification_date',
            'verification_result', 'verification_comments',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'file_hash', 'file_size', 'created_at', 'updated_at',
            'verified_by', 'verification_date'
        ]
    
    def get_file_size_display(self, obj):
        """Display file size in human readable format"""
        size = obj.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"


class AnomalyDetectionSerializer(serializers.ModelSerializer):
    """Serializer for Anomaly Detection"""
    related_user_name = serializers.CharField(source='related_user.get_full_name', read_only=True)
    related_land_parcel_ulpid = serializers.CharField(source='related_land_parcel.ulpid', read_only=True)
    investigated_by_name = serializers.CharField(source='investigated_by.get_full_name', read_only=True)
    
    class Meta:
        model = AnomalyDetection
        fields = [
            'id', 'anomaly_type', 'related_user', 'related_user_name',
            'related_land_parcel', 'related_land_parcel_ulpid',
            'anomaly_data', 'baseline_data', 'deviation_score',
            'severity_level', 'detection_method', 'model_version',
            'confidence_score', 'status', 'investigated_by',
            'investigated_by_name', 'investigation_date', 'investigation_result',
            'resolution_date', 'resolution_details', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'investigated_by',
            'investigation_date', 'resolution_date'
        ]


class PredictionModelSerializer(serializers.ModelSerializer):
    """Serializer for Prediction Model"""
    deployed_by_name = serializers.CharField(source='deployed_by.get_full_name', read_only=True)
    
    class Meta:
        model = PredictionModel
        fields = [
            'id', 'model_name', 'model_type', 'model_version',
            'description', 'training_data_period', 'accuracy_score',
            'precision_score', 'recall_score', 'f1_score',
            'model_file', 'config_file', 'is_active', 'is_production',
            'deployed_at', 'deployed_by', 'deployed_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'deployed_at', 'deployed_by', 'created_at', 'updated_at'
        ]


class ModelPredictionSerializer(serializers.ModelSerializer):
    """Serializer for Model Prediction"""
    model_name = serializers.CharField(source='model.model_name', read_only=True)
    model_type = serializers.CharField(source='model.model_type', read_only=True)
    related_user_name = serializers.CharField(source='related_user.get_full_name', read_only=True)
    related_land_parcel_ulpid = serializers.CharField(source='related_land_parcel.ulpid', read_only=True)
    
    class Meta:
        model = ModelPrediction
        fields = [
            'id', 'model', 'model_name', 'model_type', 'prediction_type',
            'input_data', 'prediction_result', 'confidence_score',
            'related_user', 'related_user_name', 'related_land_parcel',
            'related_land_parcel_ulpid', 'context_data', 'prediction_correct',
            'actual_outcome', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'prediction_correct', 'actual_outcome'
        ]


class LearningFeedbackSerializer(serializers.ModelSerializer):
    """Serializer for Learning Feedback"""
    feedback_provider_name = serializers.CharField(source='feedback_provider.get_full_name', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.get_full_name', read_only=True)
    
    class Meta:
        model = LearningFeedback
        fields = [
            'id', 'prediction', 'feedback_type', 'human_assessment',
            'confidence_rating', 'feedback_provider', 'feedback_provider_name',
            'reviewed_by', 'reviewed_by_name', 'review_date',
            'incorporated_in_training', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'feedback_provider', 'created_at', 'updated_at',
            'reviewed_by', 'review_date'
        ]


class TriggerAssessmentSerializer(serializers.Serializer):
    """Serializer for triggering assessments"""
    assessment_type = serializers.ChoiceField(choices=[
        ('MUTATION', 'Mutation Request'),
        ('BLOCKING', 'Blocking Request'),
        ('DIGITIZATION', 'Digitization Request'),
        ('OWNERSHIP_CHANGE', 'Ownership Change'),
    ])
    related_object_type = serializers.CharField(max_length=50)
    related_object_id = serializers.CharField(max_length=100)


class TriggerDocumentAnalysisSerializer(serializers.Serializer):
    """Serializer for triggering document analysis"""
    document_id = serializers.CharField(max_length=100)
    document_type = serializers.ChoiceField(choices=[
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
    ], required=False)


class TriggerAnomalyDetectionSerializer(serializers.Serializer):
    """Serializer for triggering anomaly detection"""
    anomaly_type = serializers.ChoiceField(choices=[
        ('FREQUENT_MUTATIONS', 'Frequent Mutations'),
        ('ABNORMAL_VALUE', 'Abnormal Land Value'),
        ('OFFICER_BEHAVIOR', 'Officer Behavior Anomaly'),
        ('GEOGRAPHIC_ANOMALY', 'Geographic Anomaly'),
        ('TIME_PATTERN', 'Time Pattern Anomaly'),
        ('OWNERSHIP_PATTERN', 'Ownership Pattern Anomaly'),
        ('DOCUMENT_PATTERN', 'Document Pattern Anomaly'),
    ])
    time_period = serializers.CharField(max_length=10, default='30d')


class LearningFeedbackSubmissionSerializer(serializers.Serializer):
    """Serializer for submitting learning feedback"""
    prediction_id = serializers.CharField(max_length=100)
    feedback_type = serializers.ChoiceField(choices=[
        ('CORRECTION', 'Correction'),
        ('CONFIRMATION', 'Confirmation'),
        ('REJECTION', 'Rejection'),
        ('IMPROVEMENT', 'Improvement Suggestion'),
    ])
    human_assessment = serializers.CharField(max_length=1000)
    confidence_rating = serializers.IntegerField(
        min_value=1,
        max_value=5,
        error_messages={
            'min_value': 'Confidence rating must be at least 1.',
            'max_value': 'Confidence rating cannot be more than 5.'
        }
    )
    corrected_label = serializers.CharField(max_length=100, required=False)


class AIStatisticsSerializer(serializers.Serializer):
    """Serializer for AI statistics"""
    fraud_assessments = serializers.DictField()
    document_analyses = serializers.DictField()
    anomalies = serializers.DictField()
    models = serializers.DictField()
