from django.apps import AppConfig


class LandRegistryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.land_registry'
    verbose_name = 'Land Registry & Records'
    
    def ready(self):
        """Import signals when app is ready"""
        try:
            import apps.land_registry.signals
        except ImportError:
            pass
