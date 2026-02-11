"""
URL patterns for workflow app
Includes digitization, mutation, blocking, and consent endpoints
"""

from django.urls import path, include

from .views import (
    # VRO HTML Workflow Views
    vro_digitization_new,
    vro_mutation_new,
    vro_blocking_new,
    vro_jurisdiction_lands,
    vro_land_detail,

    # API Endpoints (JSON) - Updated with comprehensive SMS
    api_digitization_requests,
    api_mutation_requests,
    api_consent_status,
    api_consent_response,
    api_ai_risk_advisories,
    api_blocking_request,
    
    # Comprehensive API endpoints
    api_digitization_request,
    api_mutation_request,
    api_sale_request,
    api_inheritance_request,
    api_document_upload,
    api_land_details,
    api_ai_risk_analysis,
    api_consent_status,
    api_otp_verification,

    # Legacy API Views
    AssistedDigitizationRequestListCreateView,
)
from .role_views import (
    # JSON API for VRO jurisdiction lands
    vro_jurisdiction_lands as vro_jurisdiction_lands_api,
)
from . import flow_urls

# Workflow URL patterns
urlpatterns = [
    # VRO HTML Workflows (screens)
    path("vro/digitization/new/", vro_digitization_new, name="vro_digitization_new"),
    path("vro/mutation/new/", vro_mutation_new, name="vro_mutation_new"),
    path("vro/blocking/new/", vro_blocking_new, name="vro_blocking_new"),
    path("vro/jurisdiction-lands/page/", vro_jurisdiction_lands, name="vro_jurisdiction_lands_page"),
    path("vro/land/<str:ulpid>/", vro_land_detail, name="vro_land_detail"),

    # VRO JSON API (used by VRO dashboard JS) - Updated with comprehensive
    path("vro/jurisdiction-lands/", vro_jurisdiction_lands_api, name="api_vro_jurisdiction_lands"),
    path("api/vro/digitization-requests/", api_digitization_requests, name="api_digitization_requests"),
    path("api/vro/mutation-requests/", api_mutation_requests, name="api_mutation_requests"),
    path("api/vro/consent-status/", api_consent_status, name="api_consent_status"),
    path("consent/status/", api_consent_status, name="wf_consent_status"),
    path("ai-risk/advisories/", api_ai_risk_advisories, name="wf_ai_risk_advisories"),
    path("api/consent-response/", api_consent_response, name="api_consent_response"),
    path("blocking/", api_blocking_request, name="api_blocking_request"),
    
    # Comprehensive API endpoints
    path("api/workflows/digitization/", api_digitization_request, name="api_digitization_request"),
    path("api/workflows/mutation/", api_mutation_request, name="api_mutation_request"),
    path("api/workflows/blocking/", api_blocking_request, name="api_blocking_request"),
    path("api/workflows/sale/", api_sale_request, name="api_sale_request"),
    path("api/workflows/inheritance/", api_inheritance_request, name="api_inheritance_request"),
    path("api/workflows/document-upload/", api_document_upload, name="api_document_upload"),
    path("api/workflows/land-details/<str:ulpid>/", api_land_details, name="api_land_details"),
    path("api/workflows/ai-risk-analysis/", api_ai_risk_analysis, name="api_ai_risk_analysis"),
    path("api/workflows/consent-status/<str:ulpid>/", api_consent_status, name="api_consent_status"),
    path("api/workflows/otp-verification/", api_otp_verification, name="api_otp_verification"),

    # Legacy API endpoints
    path("api/digitization/", AssistedDigitizationRequestListCreateView.as_view(), name="digitization_requests"),

    # Flow-based JSON APIs (flows 1–7)
    path("", include(flow_urls)),
]
