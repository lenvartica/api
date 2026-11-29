"""Authenticated server-rendered developer management workflows."""
import secrets
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count,Avg
from django.shortcuts import render,redirect,get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import API,Endpoint,Audit,Usage,Collection,SavedRequest,Webhook,Delivery,MonitorCheck,Incident
from .forms import APIForm,EndpointForm,WebhookForm
from .services.webhooks import signing_secret,enqueue

def event(user,name): Audit.objects.create(user=user,event=name)

@login_required
def apis(request,pk=None):
    obj=get_object_or_404(API,pk=pk,owner=request.user) if pk else None
    form=APIForm(request.POST or None,instance=obj)
    if request.method=='POST':
        action=request.POST.get('action','save')
        if action=='delete' and obj:
            event(request.user,'api.deleted');obj.delete();return redirect('/workspace/apis/')
        if action=='submit' and obj:
            event(request.user,f'api.review.requested:{obj.pk}');messages.success(request,'Review request recorded. An administrator must publish this API.');return redirect(request.path)
        if form.is_valid():
            api=form.save(commit=False);api.owner=request.user
            # Developer edits always return metadata to private review.
            api.published=False;api.save();event(request.user,'api.updated');enqueue(request.user,'api.updated',{'slug':api.slug})
            return redirect(f'/workspace/apis/{api.pk}/')
    return render(request,'hub/manage.html',{'section':'myapis','heading':'My APIs','form':form,'object':obj,'items':API.objects.filter(owner=request.user),'endpoints':obj.endpoints.all() if obj else []})

@login_required
def endpoint(request,pk):
    api=get_object_or_404(API,pk=pk,owner=request.user)
    form=EndpointForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        item=form.save(commit=False);item.api=api
        if not Endpoint.objects.filter(api=api,method=item.method,path=item.path).exists():
            item.save();api.published=False;api.save(update_fields=['published']);event(request.user,'endpoint.created')
            return redirect(f'/workspace/apis/{api.pk}/')
        form.add_error(None,'This endpoint already exists')
    return render(request,'hub/manage.html',{'section':'myapis','heading':'Add endpoint · '+api.name,'form':form})

@login_required
@require_POST
def endpoint_delete(request,pk):
    item=get_object_or_404(Endpoint,pk=pk,api__owner=request.user);api=item.api;item.delete();api.published=False;api.save(update_fields=['published']);event(request.user,'endpoint.deleted');return redirect(f'/workspace/apis/{api.pk}/')

@login_required
def analytics(request):
    logs=Usage.objects.filter(user=request.user)
    for key,field in [('path','path'),('method','method')]:
        if request.GET.get(key): logs=logs.filter(**{field:request.GET[key][:240]})
    from datetime import date
    for key,field in [('from','created__date__gte'),('to','created__date__lte')]:
        try:
            if request.GET.get(key): logs=logs.filter(**{field:date.fromisoformat(request.GET[key])})
        except ValueError: messages.error(request,'Invalid date filter ignored; use YYYY-MM-DD.')
    return render(request,'hub/manage.html',{'section':'analytics','heading':'Analytics & request history','logs':Paginator(logs.order_by('-created'),50).get_page(request.GET.get('page')),'summary':logs.aggregate(total=Count('id'),latency=Avg('milliseconds')),'groups':logs.values('path').annotate(total=Count('id'),latency=Avg('milliseconds')).order_by('-total'),'errors':logs.filter(status__gte=400).count()})

@login_required
def collections(request):
    if request.method=='POST':
        action=request.POST.get('action')
        if action=='create' and request.POST.get('name','').strip(): Collection.objects.create(user=request.user,name=request.POST['name'].strip()[:100])
        if action=='delete': get_object_or_404(Collection,user=request.user,pk=request.POST.get('id')).delete()
        if action=='remove': get_object_or_404(SavedRequest,user=request.user,pk=request.POST.get('id')).delete()
        if action=='assign':
            item=get_object_or_404(SavedRequest,user=request.user,pk=request.POST.get('id'))
            item.collection=get_object_or_404(Collection,user=request.user,pk=request.POST.get('collection'));item.save()
        return redirect(request.path)
    return render(request,'hub/manage.html',{'section':'collections','heading':'Collections','collections':Collection.objects.filter(user=request.user),'saved':SavedRequest.objects.filter(user=request.user).select_related('collection')})

@login_required
def webhooks(request):
    secret=None;form=WebhookForm(request.POST or None)
    if request.method=='POST':
        action=request.POST.get('action','create')
        if action!='create':
            obj=get_object_or_404(Webhook,user=request.user,pk=request.POST.get('id'))
            if action=='delete': obj.delete()
            elif action=='toggle': obj.enabled=not obj.enabled;obj.save(update_fields=['enabled'])
            elif action=='rotate': obj.secret_version=secrets.token_hex(16);obj.save(update_fields=['secret_version']);secret=signing_secret(obj)
            elif action=='test': Delivery.objects.create(webhook=obj,event='webhook.test',payload={'message':'DECAN webhook verification'})
            elif action=='retry':
                delivery=get_object_or_404(Delivery,webhook=obj,pk=request.POST.get('delivery'))
                if delivery.status=='failed': delivery.status='pending';delivery.attempts=0;delivery.next_attempt=timezone.now();delivery.save()
            event(request.user,'webhook.'+action)
            if not secret: return redirect(request.path)
        elif form.is_valid():
            hook=form.save(commit=False);hook.user=request.user;hook.secret_version=secrets.token_hex(16);hook.save();secret=signing_secret(hook);event(request.user,'webhook.created');form=WebhookForm()
    return render(request,'hub/manage.html',{'section':'webhooks','heading':'Webhooks','form':form,'secret':secret,'hooks':Webhook.objects.filter(user=request.user),'deliveries':Delivery.objects.filter(webhook__user=request.user).select_related('webhook').order_by('-created')[:50]})

@login_required
def security(request):
    form=PasswordChangeForm(request.user,request.POST or None)
    if request.method=='POST' and form.is_valid():
        user=form.save();update_session_auth_hash(request,user);event(user,'password.changed');messages.success(request,'Password updated.');return redirect(request.path)
    return render(request,'hub/manage.html',{'section':'settings','heading':'Account security','form':form,'events':Audit.objects.filter(user=request.user).order_by('-created')[:50]})

@login_required
def monitoring(request):
    return render(request,'hub/manage.html',{'section':'monitoring','heading':'Monitoring','checks':MonitorCheck.objects.filter(api__published=True).select_related('api').order_by('-created')[:100],'incidents':Incident.objects.filter(api__published=True).select_related('api').order_by('-created')[:50]})

from django.contrib.admin.views.decorators import staff_member_required
@staff_member_required(login_url='/login/')
def operations(request):
    if request.method=='POST':
        action=request.POST.get('action')
        api=get_object_or_404(API,pk=request.POST.get('id'))
        if action in ['publish','unpublish']:
            api.published=action=='publish';api.save(update_fields=['published'])
        elif action=='status':
            status=request.POST.get('status')
            if status in dict(API._meta.get_field('status').choices): api.status=status;api.save(update_fields=['status'])
        elif action=='monitor':
            from .services.monitoring import check
            try: check(api);messages.success(request,'In-process handler check recorded.')
            except ValueError as e: messages.error(request,str(e))
        elif action=='toggle_monitor' and not api.owner_id and not api.base_url:
            api.monitor_enabled=not api.monitor_enabled;api.save(update_fields=['monitor_enabled'])
        event(request.user,f'admin.api.{action}:{api.pk}')
        return redirect(request.path)
    from django.contrib.auth import get_user_model
    return render(request,'hub/operations.html',{'apis':API.objects.all().select_related('owner'),'users':get_user_model().objects.count(),'requests':Usage.objects.count(),'checks':MonitorCheck.objects.count(),'audit':Audit.objects.order_by('-created')[:50],'statuses':dict(API._meta.get_field('status').choices)})
