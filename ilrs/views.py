"""
Custom views for ILRS project
"""

from django.shortcuts import render
from django.http import HttpResponseNotFound, HttpResponseServerError
from django.views.generic import TemplateView


def custom_404(request, exception):
    """Custom 404 error handler"""
    return render(request, '404.html', status=404)


def custom_500(request):
    """Custom 500 error handler"""
    return render(request, '500.html', status=500)


class HomeView(TemplateView):
    """Home page view"""
    template_name = 'home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Home - Intelligent Land Registry System'
        return context


class AboutView(TemplateView):
    """About page view"""
    template_name = 'about.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'About - Intelligent Land Registry System'
        return context


class ServicesView(TemplateView):
    """Services page view"""
    template_name = 'services.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Services - Intelligent Land Registry System'
        return context


class HelpView(TemplateView):
    """Help page view"""
    template_name = 'help.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Help - Intelligent Land Registry System'
        return context


class ContactView(TemplateView):
    """Contact page view"""
    template_name = 'contact.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Contact - Intelligent Land Registry System'
        return context


class PrivacyView(TemplateView):
    """Privacy policy view"""
    template_name = 'privacy.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Privacy Policy - Intelligent Land Registry System'
        return context


class TermsView(TemplateView):
    """Terms of use view"""
    template_name = 'terms.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Terms of Use - Intelligent Land Registry System'
        return context


class AccessibilityView(TemplateView):
    """Accessibility view"""
    template_name = 'accessibility.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Accessibility - Intelligent Land Registry System'
        return context


class GuidelinesView(TemplateView):
    """Guidelines view"""
    template_name = 'guidelines.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Guidelines - Intelligent Land Registry System'
        return context


class FormsView(TemplateView):
    """Forms view"""
    template_name = 'forms.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Forms - Intelligent Land Registry System'
        return context


class FeesView(TemplateView):
    """Fees view"""
    template_name = 'fees.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Fees - Intelligent Land Registry System'
        return context


class ContactsView(TemplateView):
    """Contacts view"""
    template_name = 'contacts.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Contacts - Intelligent Land Registry System'
        return context


class FAQView(TemplateView):
    """FAQ view"""
    template_name = 'faq.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'FAQ - Intelligent Land Registry System'
        return context


class NotificationsView(TemplateView):
    """Notifications view"""
    template_name = 'notifications.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Notifications - Intelligent Land Registry System'
        return context


class ProfileView(TemplateView):
    """Profile view"""
    template_name = 'profile.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Profile - Intelligent Land Registry System'
        return context


class SettingsView(TemplateView):
    """Settings view"""
    template_name = 'settings.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Settings - Intelligent Land Registry System'
        return context


class MyLandView(TemplateView):
    """My land view"""
    template_name = 'my_land.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'My Land - Intelligent Land Registry System'
        return context


class SearchLandView(TemplateView):
    """Search land view"""
    template_name = 'search_land.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Search Land - Intelligent Land Registry System'
        return context


class DigitizationView(TemplateView):
    """Digitization view"""
    template_name = 'digitization.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Digitization - Intelligent Land Registry System'
        return context


class MutationView(TemplateView):
    """Mutation view"""
    template_name = 'mutation.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Mutation - Intelligent Land Registry System'
        return context


class CertificatesView(TemplateView):
    """Certificates view"""
    template_name = 'certificates.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Certificates - Intelligent Land Registry System'
        return context


class FeaturePhoneHelpView(TemplateView):
    """Feature phone help view"""
    template_name = 'feature_phone_help.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Feature Phone Help - Intelligent Land Registry System'
        return context


class APIDocsView(TemplateView):
    """API documentation view"""
    template_name = 'api_docs.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'API Documentation - Intelligent Land Registry System'
        return context
