from django.apps import AppConfig


class WorkflowsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.workflows'
    verbose_name = 'Workflows & Processes'
    
    def ready(self):
        """Import signals when app is ready"""
        try:
            import apps.workflows.signals
        except ImportError:
            pass
