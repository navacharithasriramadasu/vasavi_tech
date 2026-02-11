from django.apps import AppConfig


class AlertsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.alerts'
    verbose_name = 'Alerts & Notifications'
    
    def ready(self):
        """Import signals when app is ready"""
        try:
            import apps.alerts.signals
        except ImportError:
            pass
