"""
WSGI config for BioCS project.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biocs.settings')

application = get_wsgi_application()
