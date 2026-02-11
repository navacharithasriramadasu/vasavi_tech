"""
WSGI config for Intelligent Land Registry System (ILRS)
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')

application = get_wsgi_application()
