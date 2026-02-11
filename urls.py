"""
URL configuration for ILRS project
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from django.http import HttpResponse

# Import app URLs
from apps.authentication.urls import urlpatterns as auth_urls
from apps.land_registry.urls import urlpatterns as land_urls
from apps.workflows.urls import urlpatterns as workflow_urls
from apps.alerts.urls import urlpatterns as alert_urls
from apps.ai_engine.urls import urlpatterns as ai_urls
from apps.audit.urls import urlpatterns as audit_urls

# Health check view
def health_check(request):
    """Health check endpoint"""
    return HttpResponse("OK", status=200)

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Health check
    path('health/', health_check, name='health'),
    
    # Root URL - Home page
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    
    # Authentication URLs
    path('auth/', include(auth_urls)),
    
    # Land Registry URLs
    path('land/', include(land_urls)),
    
    # Workflow URLs
    path('workflows/', include(workflow_urls)),
    
    # Alert URLs
    path('alerts/', include(alert_urls)),
    
    # AI Engine URLs
    path('ai/', include(ai_urls)),
    
    # Audit URLs
    path('audit/', include(audit_urls)),
    
    # Static pages
    path('about/', TemplateView.as_view(template_name='about.html'), name='about'),
    path('services/', TemplateView.as_view(template_name='services.html'), name='services'),
    path('help/', TemplateView.as_view(template_name='help.html'), name='help'),
    path('contact/', TemplateView.as_view(template_name='contact.html'), name='contact'),
    path('privacy/', TemplateView.as_view(template_name='privacy.html'), name='privacy'),
    path('terms/', TemplateView.as_view(template_name='terms.html'), name='terms'),
    path('accessibility/', TemplateView.as_view(template_name='accessibility.html'), name='accessibility'),
    path('guidelines/', TemplateView.as_view(template_name='guidelines.html'), name='guidelines'),
    path('forms/', TemplateView.as_view(template_name='forms.html'), name='forms'),
    path('fees/', TemplateView.as_view(template_name='fees.html'), name='fees'),
    path('contacts/', TemplateView.as_view(template_name='contacts.html'), name='contacts'),
    path('faq/', TemplateView.as_view(template_name='faq.html'), name='faq'),
    path('notifications/', TemplateView.as_view(template_name='notifications.html'), name='notifications'),
    path('profile/', TemplateView.as_view(template_name='profile.html'), name='profile'),
    path('settings/', TemplateView.as_view(template_name='settings.html'), name='settings'),
    path('my-land/', TemplateView.as_view(template_name='my_land.html'), name='my_land'),
    path('search-land/', TemplateView.as_view(template_name='search_land.html'), name='search_land'),
    path('digitization/', TemplateView.as_view(template_name='digitization.html'), name='digitization'),
    path('mutation/', TemplateView.as_view(template_name='mutation.html'), name='mutation'),
    path('certificates/', TemplateView.as_view(template_name='certificates.html'), name='certificates'),
    path('feature-phone-help/', TemplateView.as_view(template_name='feature_phone_help.html'), name='feature_phone_help'),
    
    # API Documentation
    path('api/docs/', TemplateView.as_view(template_name='api_docs.html'), name='api_docs'),
    
    # Error pages
    path('404/', TemplateView.as_view(template_name='404.html'), name='404'),
    path('500/', TemplateView.as_view(template_name='500.html'), name='500'),
]

# Serve static and media files during development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    
    # Debug toolbar
    try:
        import debug_toolbar
        urlpatterns += [
            path('__debug__/', include(debug_toolbar.urls)),
        ]
    except ImportError:
        pass

# Custom error handlers
handler404 = 'ilrs.views.custom_404'
handler500 = 'ilrs.views.custom_500'
