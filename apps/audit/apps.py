from django.apps import AppConfig


class AuditConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.audit'
    verbose_name = 'Audit & Logging'
    
    def ready(self):
        """Import signals when app is ready"""
        try:
            import apps.audit.signals
        except ImportError:
            pass
