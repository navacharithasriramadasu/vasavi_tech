from django.apps import AppConfig


class AIEngineConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.ai_engine'
    verbose_name = 'AI Engine & Analytics'
    
    def ready(self):
        """Import signals when app is ready"""
        try:
            import apps.ai_engine.signals
        except ImportError:
            pass
