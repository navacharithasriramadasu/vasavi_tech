"""
URL configuration for Alerts app
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'alerts'

urlpatterns = [
    # Alert templates
    path('templates/', views.AlertTemplateListCreateView.as_view(), name='alert-template-list'),
    path('templates/<int:pk>/', views.AlertTemplateDetailView.as_view(), name='alert-template-detail'),
    
    # Alert logs
    path('logs/', views.AlertLogListView.as_view(), name='alert-log-list'),
    path('logs/<uuid:pk>/', views.AlertLogDetailView.as_view(), name='alert-log-detail'),
    
    # IVR sessions
    path('ivr/', views.IVRSessionListView.as_view(), name='ivr-session-list'),
    path('ivr/<uuid:pk>/', views.IVRSessionDetailView.as_view(), name='ivr-session-detail'),
    
    # USSD sessions
    path('ussd/', views.USSDSessionListView.as_view(), name='ussd-session-list'),
    path('ussd/<uuid:pk>/', views.USSDSessionDetailView.as_view(), name='ussd-session-detail'),
    
    # Notification preferences
    path('preferences/', views.NotificationPreferenceView.as_view(), name='notification-preferences'),
    
    # Alert queue (admin only)
    path('queue/', views.AlertQueueListView.as_view(), name='alert-queue'),
    
    # Delivery reports (admin only)
    path('delivery-reports/', views.DeliveryReportListView.as_view(), name='delivery-report-list'),
    
    # Custom operations
    path('send/', views.send_custom_alert, name='send-custom-alert'),
    path('statistics/', views.notification_statistics, name='notification-statistics'),
    path('test/', views.test_alert_system, name='test-alert-system'),
    
    # Webhooks
    path('webhooks/ivr/', views.ivr_webhook, name='ivr-webhook'),
    path('webhooks/ussd/', views.ussd_webhook, name='ussd-webhook'),
    path('webhooks/delivery-report/', views.delivery_report_webhook, name='delivery-report-webhook'),
]
