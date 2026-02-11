"""
ASGI config for Intelligent Land Registry System (ILRS)
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')

application = get_asgi_application()
