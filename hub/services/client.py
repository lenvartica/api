import hmac
from django.conf import settings

def client_ip(request):
    secret=getattr(settings,'EDGE_SHARED_SECRET','')
    if secret and hmac.compare_digest(secret,request.headers.get('X-Decan-Edge-Secret','')):
        return request.headers.get('CF-Connecting-IP',request.META.get('REMOTE_ADDR',''))
    return request.META.get('REMOTE_ADDR','')
