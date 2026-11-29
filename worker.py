"""Cloudflare entrypoint; staging runtime validation is still required."""
import os
os.environ['CLOUDFLARE_RUNTIME'] = '1'
os.environ['DECAN_ENV'] = 'production'
from workers import WorkerEntrypoint, wsgi
from django.core.wsgi import get_wsgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
application = get_wsgi_application()
class Default(WorkerEntrypoint):
    async def fetch(self, request):
        return await wsgi.fetch(application, request, self.env)
