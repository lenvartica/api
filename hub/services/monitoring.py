import time
from django.test import Client
from hub.models import MonitorCheck
BUILTIN_PATHS={'/v1/health','/v1/apis','/v1/status','/v1/docs','/v1/tools/uuid'}

def check(api):
    if api.owner_id or api.path not in BUILTIN_PATHS or api.base_url:
        raise ValueError('Only built-in in-process checks are enabled in this release')
    start=time.perf_counter();code=0;error=''
    try: code=Client(HTTP_HOST='localhost').get(api.path,secure=True).status_code
    except Exception: error='Handler check failed'
    return MonitorCheck.objects.create(api=api,success=200<=code<300,status_code=code,latency_ms=(time.perf_counter()-start)*1000,error=error)
