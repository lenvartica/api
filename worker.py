"""Cloudflare entrypoint (Django on Python Workers with D1 via django-cf)."""
import os
os.environ['CLOUDFLARE_RUNTIME'] = '1'
os.environ['DECAN_ENV'] = 'production'
# The D1 backend calls Cloudflare asynchronously from synchronous ORM code; without this Django raises
# SynchronousOnlyOperation inside the Workers event loop.
os.environ['DJANGO_ALLOW_ASYNC_UNSAFE'] = 'true'
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
from workers import WorkerEntrypoint
from django.core.wsgi import get_wsgi_application
from django_cf import DjangoCF

application = get_wsgi_application()


class Default(DjangoCF, WorkerEntrypoint):
    async def get_app(self):
        return application
