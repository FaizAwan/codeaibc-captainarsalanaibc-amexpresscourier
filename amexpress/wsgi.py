"""WSGI entry point for AM Express."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "amexpress.settings")

application = get_wsgi_application()