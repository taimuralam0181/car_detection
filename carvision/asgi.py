"""
ASGI config for carvision project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "carvision.settings")

application = get_asgi_application()
