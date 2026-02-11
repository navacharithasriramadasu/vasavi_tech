"""
URL configuration for AI Engine app
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'ai_engine'

urlpatterns = [
    # Fraud risk assessments
    path('fraud-assessments/', views.FraudRiskAssessmentListView.as_view(), name='fraud-assessment-list'),
    path('fraud-assessments/<uuid:pk>/', views.FraudRiskAssessmentDetailView.as_view(), name='fraud-assessment-detail'),
    
    # Document analyses
    path('document-analyses/', views.DocumentAnalysisListView.as_view(), name='document-analysis-list'),
    path('document-analyses/<uuid:pk>/', views.DocumentAnalysisDetailView.as_view(), name='document-analysis-detail'),
    
    # Anomaly detections
    path('anomalies/', views.AnomalyDetectionListView.as_view(), name='anomaly-list'),
    path('anomalies/<uuid:pk>/', views.AnomalyDetectionDetailView.as_view(), name='anomaly-detail'),
    
    # Prediction models (admin only)
    path('models/', views.PredictionModelListView.as_view(), name='model-list'),
    path('predictions/', views.ModelPredictionListView.as_view(), name='prediction-list'),
    
    # Learning feedback
    path('feedback/', views.submit_learning_feedback, name='submit-feedback'),
    
    # AI operations
    path('assess-fraud/', views.trigger_fraud_assessment, name='trigger-fraud-assessment'),
    # path('analyze-document/', views.trigger_document_analysis, name='trigger-document-analysis'),  # Temporarily commented out
    path('detect-anomalies/', views.trigger_anomaly_detection, name='trigger-anomaly-detection'),
    
    # Statistics (admin only)
    path('statistics/', views.ai_statistics, name='ai-statistics'),
]
