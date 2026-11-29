import time,uuid
from .models import Usage
class RecordUsage:
    def __init__(self,get_response): self.get_response=get_response
    def __call__(self,request):
        start=time.perf_counter()
        response=self.get_response(request)
        response['X-Request-ID']=uuid.uuid4().hex
        response['Referrer-Policy']='same-origin'
        response['Content-Security-Policy']="default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        if request.path.startswith(('/workspace/','/dashboard/','/internal/')):
            response['Cache-Control']='no-store';response['X-Robots-Tag']='noindex'
        if request.path.startswith('/v1/'):
            response['Cache-Control']='no-store'
            Usage.objects.create(user=request.user if request.user.is_authenticated else getattr(request,'api_user',None),key=getattr(request,'api_key',None),path=request.path[:240],method=request.method,status=response.status_code,milliseconds=(time.perf_counter()-start)*1000)
        return response

class AbuseProtection:
    def __init__(self,get_response): self.get_response=get_response
    def __call__(self,request):
        import hashlib
        from django.conf import settings
        from django.http import JsonResponse
        from .services.quotas import consume
        # REMOTE_ADDR is deliberately not read from untrusted forwarding headers.
        from .services.client import client_ip
        ip=client_ip(request) or 'unknown'
        identity=hashlib.sha256((settings.SECRET_KEY+ip).encode()).hexdigest()
        auth_paths=['/login/','/register/','/v1/auth/login','/v1/auth/register','/control/login/']
        if request.method=='POST' and request.path in auth_paths:
            if not consume('auth:'+identity,20,60):
                response=JsonResponse({'error':'Too many authentication attempts. Retry later.'},status=429);response['Retry-After']='60';return response
        if request.path.startswith('/v1/'):
            try: length=int(request.META.get('CONTENT_LENGTH') or 0)
            except ValueError: return JsonResponse({'error':'Invalid content length'},status=400)
            if length>262144:
                return JsonResponse({'error':'Request body too large'},status=413)
            if not consume('public:'+identity,300,60):
                response=JsonResponse({'error':'Request rate exceeded'},status=429);response['Retry-After']='60';return response
        return self.get_response(request)
