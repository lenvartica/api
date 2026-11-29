import csv,hashlib,json,secrets,time
from datetime import timedelta
from functools import wraps
from django.contrib.auth import login,logout,authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm,AuthenticationForm
from django.core.paginator import Paginator
from django.db.models import Count,Avg
from django.http import JsonResponse,HttpResponse
from django.shortcuts import render,redirect,get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST,require_http_methods
from .models import API,APIKey,Usage,Audit,SavedRequest
from .services.client import client_ip

def page(request,section='home'):
    apis=API.objects.filter(published=True)
    q=request.GET.get('q','')[:100]
    if q: apis=apis.filter(name__icontains=q)
    if request.GET.get('category'): apis=apis.filter(category=request.GET['category'])
    for param,field in [('status','status'),('version','version')]:
        if request.GET.get(param): apis=apis.filter(**{field:request.GET[param]})
    if request.GET.get('auth') in ['public','key']: apis=apis.filter(authentication=request.GET['auth']=='key')
    if request.GET.get('free')=='1': apis=apis.filter(free_access=True)
    if request.GET.get('slug'): get_object_or_404(apis,slug=request.GET['slug'])
    if section=='playground': return render(request,'hub/playground.html',{'section':section})
    return render(request,'hub/portal.html',{'section':section,'apis':apis,'categories':API.objects.filter(published=True).values_list('category',flat=True).distinct(),'q':q,'detail':apis.filter(slug=request.GET.get('slug')).first()})

def signup(request):
    form=UserCreationForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        user=form.save();login(request,user);Audit.objects.create(user=user,event='account.created');return redirect('/dashboard/')
    return render(request,'hub/auth.html',{'form':form,'title':'Create your developer account','signup':True})

def signin(request):
    form=AuthenticationForm(request,data=request.POST or None)
    if request.method=='POST' and form.is_valid():
        login(request,form.get_user());return redirect('/dashboard/')
    return render(request,'hub/auth.html',{'form':form,'title':'Welcome back'})

@require_POST
def signout(request):
    logout(request);return redirect('/')

@login_required
def dashboard(request):
    secret=None
    if request.method=='POST':
        action=request.POST.get('action')
        if action=='create':
            secret='dk_test_'+secrets.token_urlsafe(32)
            APIKey.objects.create(user=request.user,name=request.POST.get('name','New key')[:80],prefix=secret[:16],digest=hashlib.sha256(secret.encode()).hexdigest(),expires=timezone.now()+timedelta(days=90))
            Audit.objects.create(user=request.user,event='key.created')
        elif action in ('revoke','rotate'):
            key=get_object_or_404(APIKey,user=request.user,pk=request.POST.get('id'))
            key.revoked=True;key.save(update_fields=['revoked']);Audit.objects.create(user=request.user,event='key.'+action)
            if action=='rotate':
                secret='dk_test_'+secrets.token_urlsafe(32)
                APIKey.objects.create(user=request.user,name=key.name,prefix=secret[:16],digest=hashlib.sha256(secret.encode()).hexdigest(),expires=timezone.now()+timedelta(days=90))
    logs=Usage.objects.filter(user=request.user)
    if request.GET.get('export')=='csv':
        response=HttpResponse(content_type='text/csv');response['Content-Disposition']='attachment; filename="usage.csv"'
        writer=csv.writer(response);writer.writerow(['time','path','method','status','milliseconds'])
        for row in logs.order_by('-created')[:10000]: writer.writerow([row.created,row.path,row.method,row.status,round(row.milliseconds,2)])
        return response
    total=logs.count()
    response=render(request,'hub/dashboard.html',{'keys':APIKey.objects.filter(user=request.user).order_by('-created'),'secret':secret,'logs':logs.order_by('-created')[:25],'total':total,'today':logs.filter(created__date=timezone.localdate()).count(),'errors':logs.filter(status__gte=400).count(),'active':APIKey.objects.filter(user=request.user,revoked=False,expires__gt=timezone.now()).count(),'saved':SavedRequest.objects.filter(user=request.user)})
    response['Cache-Control']='no-store';response['X-Robots-Tag']='noindex';return response

def api_guard(view):
    @wraps(view)
    def wrapped(request,*args,**kwargs):
        auth=request.headers.get('Authorization','')
        if request.user.is_authenticated and not auth: request.api_user=request.user
        else:
            if not auth.startswith('Bearer '): return JsonResponse({'error':'API key required'},status=401)
            digest=hashlib.sha256(auth[7:].encode()).hexdigest()
            key=APIKey.objects.filter(digest=digest,revoked=False,expires__gt=timezone.now()).select_related('user').first()
            if not key or not key.user.is_active: return JsonResponse({'error':'Invalid or expired API key'},status=401)
            import ipaddress
            if key.allowed_origins and request.headers.get('Origin') not in key.allowed_origins: return JsonResponse({'error':'Origin restricted'},status=403)
            if key.allowed_ips:
                try: allowed=any(ipaddress.ip_address(client_ip(request)) in ipaddress.ip_network(v,strict=False) for v in key.allowed_ips)
                except ValueError: allowed=False
                if not allowed: return JsonResponse({'error':'IP restricted'},status=403)
            request.api_key=key;request.api_user=key.user
        # Local database quota only. Distributed production quotas require gateway coordination.
        count=Usage.objects.filter(user=request.api_user,created__gte=timezone.now()-timedelta(minutes=1)).count()
        if count>=60:
            response=JsonResponse({'error':'Rate limit exceeded'},status=429);response['Retry-After']='60'
        else: response=view(request,*args,**kwargs)
        response['RateLimit-Limit']='60';response['RateLimit-Remaining']=str(max(0,59-count));response['RateLimit-Reset']=str(int(time.time())+60)
        return response
    return wrapped

@require_http_methods(['GET','HEAD'])
def health(request):
    API.objects.exists()
    return JsonResponse({'status':'ok','database':'reachable','version':'0.2.0','environment':'development' if __import__('django.conf',fromlist=['settings']).settings.DEBUG else 'production'})

@require_http_methods(['GET'])
def registry(request,slug=None):
    apis=API.objects.filter(published=True).order_by('name')
    for param,field in [('category','category'),('status','status'),('version','version')]:
        if request.GET.get(param): apis=apis.filter(**{field:request.GET[param][:100]})
    if request.GET.get('q'): apis=apis.filter(name__icontains=request.GET['q'][:100])
    if request.GET.get('auth') in ['public','key']: apis=apis.filter(authentication=request.GET['auth']=='key')
    if request.GET.get('free')=='1': apis=apis.filter(free_access=True)
    def item(a):
        return {'name':a.name,'slug':a.slug,'description':a.description,'version':a.version,'path':a.path,'base_url':a.base_url,'method':a.method,'status':a.status,'status_source':'administrator-controlled','authentication':a.authentication,'category':a.category,'rate_limit':a.rate_limit,'free_access':a.free_access,'tags':a.tags.split(',') if a.tags else [],'documentation':a.documentation,'updated':a.updated.isoformat(),'maintainer':a.owner.username if a.owner_id else 'DECAN KONNECT','endpoints':list(a.endpoints.values('method','path','summary','parameters','request_schema','response_example'))}
    if slug: return JsonResponse(item(get_object_or_404(apis,slug=slug)))
    page=Paginator(apis,50).get_page(request.GET.get('page'))
    return JsonResponse({'results':[item(a) for a in page],'count':page.paginator.count,'page':page.number,'pages':page.paginator.num_pages})

@require_http_methods(['GET'])
@api_guard
def account(request):
    return JsonResponse({'username':request.api_user.username,'scope':'read'})

@require_http_methods(['GET'])
@api_guard
def usage(request):
    logs=Usage.objects.filter(user=request.api_user)
    return JsonResponse({'requests':logs.count(),'errors':logs.filter(status__gte=400).count(),'latency_ms':logs.aggregate(value=Avg('milliseconds'))['value']})

@require_http_methods(['GET'])
def status(request):
    services=[]
    for api in API.objects.filter(published=True).prefetch_related('checks'):
        last=api.checks.order_by('-created').first()
        services.append({'name':api.name,'status':api.status,'source':'administrator-controlled','last_check':{'kind':last.kind,'success':last.success,'status_code':last.status_code,'latency_ms':last.latency_ms,'created':last.created.isoformat()} if last else None})
    return JsonResponse({'monitoring':'in-process checks only; scheduler not provisioned','services':services})

@require_http_methods(['GET'])
def docs_json(request):
    return JsonResponse({'openapi':'3.0.3','info':{'title':'DECAN KONNECT API HUB','version':'0.2.0'},'paths':{p:{'get':{'summary':s,'responses':{'200':{'description':'Success'}}}} for p,s in [('/v1/health','Database health'),('/v1/apis','Public registry'),('/v1/status','Administrator-controlled status'),('/v1/account','Authenticated account'),('/v1/usage','Authenticated usage')]}})

@require_POST
@login_required
def save_request(request):
    path=request.POST.get('path','')
    if path not in ['/v1/health','/v1/apis','/v1/status','/v1/account','/v1/usage','/v1/docs','/v1/tools/uuid','/v1/analytics','/v1/monitoring']:
        return JsonResponse({'error':'Destination not allowed'},status=400)
    SavedRequest.objects.create(user=request.user,name=request.POST.get('name','Saved request')[:100],path=path)
    return JsonResponse({'saved':True})
