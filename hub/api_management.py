"""JSON account and key management. Mutations require session + CSRF, never read-only keys."""
import hashlib,json,secrets,uuid
from datetime import timedelta,date
from functools import wraps
from django.contrib.auth import authenticate,login,logout,get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count,Avg
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from .models import APIKey,Audit,Usage,MonitorCheck
from .views import api_guard
from .services.webhooks import enqueue

def json_input(view):
    @wraps(view)
    def wrapper(request,*args,**kwargs):
        try:
            data=json.loads(request.body or b'{}')
            if not isinstance(data,dict): raise ValueError()
        except (ValueError,UnicodeDecodeError): return JsonResponse({'error':'Expected a JSON object'},status=400)
        request.payload=data
        return view(request,*args,**kwargs)
    return wrapper

def session_only(view):
    @wraps(view)
    def wrapper(request,*args,**kwargs):
        if not request.user.is_authenticated or request.headers.get('Authorization'): return JsonResponse({'error':'A signed-in session is required; read-only API keys cannot manage accounts'},status=403)
        return view(request,*args,**kwargs)
    return wrapper

@require_http_methods(['POST'])
@json_input
def register(request):
    form=UserCreationForm(request.payload)
    if not form.is_valid(): return JsonResponse({'errors':form.errors.get_json_data()},status=400)
    user=form.save();login(request,user);Audit.objects.create(user=user,event='account.created');return JsonResponse({'username':user.username},status=201)

@require_http_methods(['POST'])
@json_input
def signin(request):
    username=request.payload.get('username','');password=request.payload.get('password','')
    if not isinstance(username,str) or not isinstance(password,str): return JsonResponse({'error':'Invalid credentials'},status=400)
    user=authenticate(request,username=username[:150],password=password)
    if not user: return JsonResponse({'error':'Invalid credentials'},status=401)
    login(request,user);Audit.objects.create(user=user,event='account.login');return JsonResponse({'username':user.username})

@require_http_methods(['POST'])
@session_only
def signout(request):
    logout(request);return JsonResponse({'signed_out':True})

def key_json(key):
    return {'id':key.pk,'name':key.name,'prefix':key.prefix,'scope':key.scope,'environment':key.environment,'expires':key.expires.isoformat(),'revoked':key.revoked,'allowed_origins':key.allowed_origins,'allowed_ips':key.allowed_ips}

def new_key(user,data):
    env=data.get('environment','test')
    if env not in ['test','live']: raise ValueError('environment must be test or live')
    name=data.get('name','API key')
    if not isinstance(name,str) or not name.strip() or len(name)>80: raise ValueError('name must contain 1–80 characters')
    days=data.get('expires_in_days',90)
    if isinstance(days,bool) or not isinstance(days,int) or not 1<=days<=90: raise ValueError('expiry must be 1–90 days')
    origins=data.get('allowed_origins',[]);ips=data.get('allowed_ips',[])
    if not isinstance(origins,list) or len(origins)>20 or not isinstance(ips,list) or len(ips)>20: raise ValueError('restrictions must be lists with at most 20 values')
    from urllib.parse import urlsplit
    import ipaddress
    for origin in origins:
        if not isinstance(origin,str): raise ValueError('Invalid origin')
        p=urlsplit(origin)
        if p.scheme!='https' or not p.hostname or p.path or p.query or p.fragment or p.username: raise ValueError('Origins must be exact HTTPS origins without paths')
    for ip in ips: ipaddress.ip_network(ip,strict=False)
    secret='dk_'+env+'_'+secrets.token_urlsafe(32)
    key=APIKey.objects.create(user=user,name=name.strip(),environment=env,prefix=secret[:16],digest=hashlib.sha256(secret.encode()).hexdigest(),expires=timezone.now()+timedelta(days=days),allowed_ips=ips,allowed_origins=origins)
    return key,secret

@require_http_methods(['GET','POST','DELETE'])
@session_only
@json_input
def keys(request,pk=None):
    if pk:
        key=get_object_or_404(APIKey,user=request.user,pk=pk)
        if request.method!='DELETE': return JsonResponse({'error':'Use DELETE for key revocation'},status=405)
        key.revoked=True;key.save(update_fields=['revoked']);Audit.objects.create(user=request.user,event='key.revoked');enqueue(request.user,'key.revoked',{'key_id':key.pk});return JsonResponse({'revoked':True})
    if request.method=='GET': return JsonResponse({'results':[key_json(k) for k in APIKey.objects.filter(user=request.user)]})
    if request.method!='POST': return JsonResponse({'error':'Key id required'},status=400)
    try: key,secret=new_key(request.user,request.payload)
    except (ValueError,TypeError): return JsonResponse({'error':'Invalid key name, environment, expiry or restrictions'},status=400)
    Audit.objects.create(user=request.user,event='key.created');enqueue(request.user,'key.created',{'key_id':key.pk})
    response=JsonResponse({**key_json(key),'secret':secret},status=201);response['Cache-Control']='no-store';return response

@require_http_methods(['POST'])
@session_only
def rotate(request,pk):
    key=get_object_or_404(APIKey,user=request.user,pk=pk,revoked=False)
    from django.db import transaction
    with transaction.atomic():
        new,secret=new_key(request.user,{'name':key.name,'environment':key.environment,'allowed_ips':key.allowed_ips,'allowed_origins':key.allowed_origins})
        key.revoked=True;key.save(update_fields=['revoked'])
        Audit.objects.create(user=request.user,event='key.rotated')
    enqueue(request.user,'key.rotated',{'old_key_id':key.pk,'key_id':new.pk})
    response=JsonResponse({**key_json(new),'secret':secret},status=201);response['Cache-Control']='no-store';return response

@require_http_methods(['GET'])
@api_guard
def analytics(request):
    logs=Usage.objects.filter(user=request.api_user)
    try:
        if request.GET.get('from'): logs=logs.filter(created__date__gte=date.fromisoformat(request.GET['from']))
        if request.GET.get('to'): logs=logs.filter(created__date__lte=date.fromisoformat(request.GET['to']))
    except ValueError: return JsonResponse({'error':'Dates must use YYYY-MM-DD'},status=400)
    if request.GET.get('path'): logs=logs.filter(path=request.GET['path'][:240])
    return JsonResponse({'summary':logs.aggregate(requests=Count('id'),latency_ms=Avg('milliseconds')),'errors':logs.filter(status__gte=400).count(),'endpoints':list(logs.values('path','method').annotate(requests=Count('id')).order_by('-requests')[:100]),'days':list(logs.annotate(day=TruncDate('created')).values('day').annotate(requests=Count('id')).order_by('-day')[:366])})

@require_http_methods(['GET'])
@api_guard
def monitoring(request):
    return JsonResponse({'kind':'in-process checks, not external uptime','checks':list(MonitorCheck.objects.filter(api__published=True).values('api__name','success','status_code','latency_ms','kind','created').order_by('-created')[:100])})

@require_http_methods(['GET'])
def uuid_tool(request): return JsonResponse({'uuid':str(uuid.uuid4()),'version':4})

@require_http_methods(['POST','PUT','PATCH','DELETE','HEAD','GET'])
@json_input
def echo(request):
    # Deliberately omits authentication headers/cookies; bounded JSON only.
    data=request.payload
    if any(k.lower() in ['password','secret','token','authorization','api_key'] for k in data): return JsonResponse({'error':'Do not submit secrets to the public echo tool'},status=400)
    return JsonResponse({'method':request.method,'query':dict(request.GET),'body':data})

@require_http_methods(['GET'])
def edge_identity(request):
    """Service-only identity check: excluded from public gateway and usage/quota recursion."""
    import hmac,ipaddress
    from django.conf import settings
    secret=getattr(settings,'EDGE_SHARED_SECRET','')
    if not secret or not hmac.compare_digest(request.headers.get('X-Decan-Edge-Secret',''),secret):
        return JsonResponse({'error':'Not found'},status=404)
    auth=request.headers.get('Authorization','')
    if not auth:
        if request.user.is_authenticated: return JsonResponse({'username':request.user.username})
        return JsonResponse({'error':'Unauthorized'},status=401)
    if not auth.startswith('Bearer '): return JsonResponse({'error':'Unauthorized'},status=401)
    key=APIKey.objects.filter(digest=hashlib.sha256(auth[7:].encode()).hexdigest(),revoked=False,expires__gt=timezone.now(),user__is_active=True).select_related('user').first()
    if not key: return JsonResponse({'error':'Unauthorized'},status=401)
    if key.allowed_origins and request.headers.get('Origin') not in key.allowed_origins: return JsonResponse({'error':'Origin restricted'},status=403)
    if key.allowed_ips:
        # The shared-secret-gated service request is the sole trusted forwarding source.
        try: allowed=any(ipaddress.ip_address(request.headers.get('CF-Connecting-IP','')) in ipaddress.ip_network(v,strict=False) for v in key.allowed_ips)
        except ValueError: allowed=False
        if not allowed: return JsonResponse({'error':'IP restricted'},status=403)
    return JsonResponse({'username':key.user.username})
