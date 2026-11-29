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
        if request.path.startswith('/v1/'):
            Usage.objects.create(user=request.user if request.user.is_authenticated else getattr(request,'api_user',None),key=getattr(request,'api_key',None),path=request.path[:240],method=request.method,status=response.status_code,milliseconds=(time.perf_counter()-start)*1000)
        return response
