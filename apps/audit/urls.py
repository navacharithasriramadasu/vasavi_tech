"""
URL configuration for Audit app
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'audit'

urlpatterns = [
    # Audit logs
    path('logs/', views.AuditLogListView.as_view(), name='audit-log-list'),
    path('logs/<str:log_id>/', views.AuditLogDetailView.as_view(), name='audit-log-detail'),
    
    # User activity
    path('activity/', views.UserActivitySummaryView.as_view(), name='user-activity-summary'),
    
    # System statistics
    path('statistics/', views.SystemAuditStatsView.as_view(), name='system-audit-stats'),
    
    # Compliance reports
    path('compliance/', views.ComplianceReportView.as_view(), name='compliance-report'),
    
    # Export functionality
    path('export/', views.export_audit_logs, name='export-audit-logs'),
]
