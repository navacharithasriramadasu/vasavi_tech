"""
ILRS Core Flow URLs
Maps all 7 critical flows to their respective endpoints
"""

from django.urls import path, include
from . import flow_views

app_name = 'workflows'

urlpatterns = [
    # FLOW 1: Land Record Digitization
    path('digitization/', flow_views.Flow1DigitizationView.as_view(), name='digitization'),
    path('digitization/<uuid:request_id>/', flow_views.Flow1DigitizationView.as_view(), name='digitization_detail'),
    
    # FLOW 2: Mutation Request (Critical Flow)
    path('mutation/', flow_views.Flow2MutationRequestView.as_view(), name='mutation'),
    path('mutation/<uuid:request_id>/', flow_views.Flow2MutationRequestView.as_view(), name='mutation_detail'),
    
    # FLOW 3: Record Blocking/Freezing
    path('blocking/', flow_views.Flow3BlockingRequestView.as_view(), name='blocking'),
    path('blocking/<uuid:request_id>/', flow_views.Flow3BlockingRequestView.as_view(), name='blocking_detail'),
    
    # FLOW 4: Feature Phone Consent
    path('consent/', flow_views.Flow4ConsentView.as_view(), name='consent'),
    path('consent/pending/', flow_views.Flow4ConsentView.as_view(), name='pending_consent'),
    
    # FLOW 5: AI Fraud Risk Analysis
    path('ai-risk/', flow_views.Flow5AIRiskView.as_view(), name='ai_risk'),
    
    # FLOW 6: Fake Document Detection
    path('document-verification/', flow_views.Flow6DocumentVerificationView.as_view(), name='document_verification'),
    
    # FLOW 7: Immutable Audit Logging
    path('audit/', flow_views.Flow7AuditLogView.as_view(), name='audit_logs'),
    
    # System Status
    path('system-status/', flow_views.system_status_view, name='system_status'),
]
