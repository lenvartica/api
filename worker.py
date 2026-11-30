"""Cloudflare entrypoint (Django on Python Workers with D1 via django-cf)."""
import os
os.environ['CLOUDFLARE_RUNTIME'] = '1'
os.environ['DECAN_ENV'] = 'production'
os.environ['DJANGO_ALLOW_ASYNC_UNSAFE'] = 'true'
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
from workers import WorkerEntrypoint, Response
from django.core.wsgi import get_wsgi_application
from django_cf import DjangoCF

application = get_wsgi_application()


class Default(DjangoCF, WorkerEntrypoint):
    def get_app(self):  # must be synchronous: django_cf calls it without await
        return application

    async def fetch(self, request):
        try:
            return await super().fetch(request)
        except Exception:
            import traceback
            # Temporary diagnostics (remove DECAN_DEBUG_ERRORS from wrangler.jsonc when done).
            if str(getattr(self.env, 'DECAN_DEBUG_ERRORS', '') or '') == '1':
                return Response(traceback.format_exc(), status=500, headers={'content-type': 'text/plain'})
            raise
