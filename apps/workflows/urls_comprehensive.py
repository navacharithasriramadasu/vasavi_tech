"""
Comprehensive URL patterns for all VRO functions
"""

from django.urls import path
from . import views_comprehensive

urlpatterns = [
    # VRO Dashboard
    path('dashboard/comprehensive/', views_comprehensive.vro_dashboard_comprehensive, name='vro_dashboard_comprehensive'),
    
    # Digitization Functions
    path('api/workflows/digitization/', views_comprehensive.api_digitization_request, name='api_digitization_request'),
    
    # Mutation Functions
    path('api/workflows/mutation/', views_comprehensive.api_mutation_request, name='api_mutation_request'),
    
    # Blocking Functions
    path('api/workflows/blocking/', views_comprehensive.api_blocking_request, name='api_blocking_request'),
    
    # Sale Functions
    path('api/workflows/sale/', views_comprehensive.api_sale_request, name='api_sale_request'),
    
    # Inheritance Functions
    path('api/workflows/inheritance/', views_comprehensive.api_inheritance_request, name='api_inheritance_request'),
    
    # Document Functions
    path('api/workflows/document-upload/', views_comprehensive.api_document_upload, name='api_document_upload'),
    
    # Land Details Functions
    path('api/workflows/land-details/<str:ulpid>/', views_comprehensive.api_land_details, name='api_land_details'),
    
    # AI Risk Analysis
    path('api/workflows/ai-risk-analysis/', views_comprehensive.api_ai_risk_analysis, name='api_ai_risk_analysis'),
    
    # Consent Status
    path('api/workflows/consent-status/<str:ulpid>/', views_comprehensive.api_consent_status, name='api_consent_status'),
    
    # OTP Functions
    path('api/workflows/otp-verification/', views_comprehensive.api_otp_verification, name='api_otp_verification'),
]
