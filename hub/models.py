from django.db import models
from django.conf import settings
from django.utils import timezone

class API(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    owner = models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL)
    base_url = models.URLField(blank=True)
    tags = models.CharField(max_length=240,blank=True)
    documentation = models.TextField(blank=True)
    rate_limit = models.PositiveIntegerField(default=60)
    free_access = models.BooleanField(default=True)
    monitor_enabled = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True,null=True)
    category = models.CharField(max_length=60,default='Developer tools')
    version = models.CharField(max_length=20,default='v1')
    path = models.CharField(max_length=240)
    method = models.CharField(max_length=10,default='GET')
    authentication = models.BooleanField(default=False)
    published = models.BooleanField(default=True)
    status = models.CharField(max_length=30,choices=[(s,s) for s in ['Operational','Beta','Experimental','Deprecated','Maintenance','Offline']],default='Beta')
    updated = models.DateTimeField(auto_now=True)
    def __str__(self): return self.name

class APIKey(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    name = models.CharField(max_length=80)
    environment = models.CharField(max_length=10,default='test')
    allowed_ips = models.JSONField(default=list,blank=True)
    allowed_origins = models.JSONField(default=list,blank=True)
    prefix = models.CharField(max_length=30)
    digest = models.CharField(max_length=64,unique=True)
    scope = models.CharField(max_length=20,default='read')
    created = models.DateTimeField(auto_now_add=True)
    expires = models.DateTimeField()
    revoked = models.BooleanField(default=False)

class Usage(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,null=True,on_delete=models.SET_NULL)
    key = models.ForeignKey(APIKey,null=True,on_delete=models.SET_NULL)
    path = models.CharField(max_length=240)
    method = models.CharField(max_length=10)
    status = models.IntegerField()
    milliseconds = models.FloatField()
    created = models.DateTimeField(auto_now_add=True,db_index=True)

class Audit(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,null=True,on_delete=models.SET_NULL)
    event = models.CharField(max_length=120)
    created = models.DateTimeField(auto_now_add=True)

class SavedRequest(models.Model):
    collection = models.ForeignKey('Collection',null=True,blank=True,on_delete=models.SET_NULL)
    method = models.CharField(max_length=10,default='GET')
    query = models.JSONField(default=dict,blank=True)
    body = models.JSONField(default=dict,blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    path = models.CharField(max_length=240)
    created = models.DateTimeField(auto_now_add=True)

class Endpoint(models.Model):
    api = models.ForeignKey(API,on_delete=models.CASCADE,related_name='endpoints')
    method = models.CharField(max_length=10,default='GET')
    path = models.CharField(max_length=240)
    summary = models.CharField(max_length=200)
    parameters = models.JSONField(default=list,blank=True)
    request_schema = models.JSONField(default=dict,blank=True)
    response_example = models.JSONField(default=dict,blank=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['api','method','path'],name='endpoint_unique')]

class Collection(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    created = models.DateTimeField(auto_now_add=True)

class MonitorCheck(models.Model):
    api = models.ForeignKey(API,on_delete=models.CASCADE,related_name='checks')
    success = models.BooleanField()
    status_code = models.PositiveIntegerField(default=0)
    latency_ms = models.FloatField(default=0)
    kind = models.CharField(max_length=30,default='in-process')
    error = models.CharField(max_length=100,blank=True)
    created = models.DateTimeField(auto_now_add=True,db_index=True)

class Incident(models.Model):
    api = models.ForeignKey(API,on_delete=models.CASCADE)
    title = models.CharField(max_length=160)
    message = models.TextField()
    resolved = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

class Webhook(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    url = models.URLField(max_length=500)
    events = models.JSONField(default=list)
    enabled = models.BooleanField(default=True)
    secret_version = models.CharField(max_length=40)
    created = models.DateTimeField(auto_now_add=True)

class Delivery(models.Model):
    webhook = models.ForeignKey(Webhook,on_delete=models.CASCADE,related_name='deliveries')
    event = models.CharField(max_length=80)
    payload = models.JSONField(default=dict)
    status = models.CharField(max_length=20,default='pending')
    attempts = models.PositiveIntegerField(default=0)
    response_code = models.PositiveIntegerField(default=0)
    error = models.CharField(max_length=100,blank=True)
    next_attempt = models.DateTimeField(default=timezone.now)
    created = models.DateTimeField(auto_now_add=True)

class QuotaBucket(models.Model):
    identity = models.CharField(max_length=180)
    window = models.BigIntegerField()
    count = models.PositiveIntegerField(default=0)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['identity','window'],name='quota_unique')]
