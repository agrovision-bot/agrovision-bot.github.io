# -*- coding: utf-8 -*-
"""WSGI konfiqurasiyası."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "agrovision.settings")

application = get_wsgi_application()
