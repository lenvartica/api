from django.db import models
from django.conf import settings

class API(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    category = models.CharField(max_length=60,default='Developer tools')
    version = models.CharField(max_length=20,default='v1')
    path = models.CharField(max_length=240)
    method = models.CharField(max_length=10,default='GET')
    authentication = models.BooleanField(default=False)
    published = models.BooleanField(default=True)
    status = models.CharField(max_length=30,choices=[('Beta','Beta'),('Maintenance','Maintenance'),('Deprecated','Deprecated')],default='Beta')
    updated = models.DateTimeField(auto_now=True)
    def __str__(self): return self.name

class APIKey(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    name = models.CharField(max_length=80)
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
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    path = models.CharField(max_length=240)
    created = models.DateTimeField(auto_now_add=True)
