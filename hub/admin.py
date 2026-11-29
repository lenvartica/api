from django.contrib import admin
from .models import API,Endpoint,APIKey,Usage,Audit,SavedRequest,Collection,MonitorCheck,Incident,Webhook,Delivery
admin.site.site_header='DECAN KONNECT · Administration'
class EndpointInline(admin.TabularInline):
    model=Endpoint
    extra=0
@admin.register(API)
class APIAdmin(admin.ModelAdmin):
    list_display=('name','owner','version','published','status','monitor_enabled')
    list_filter=('published','status','category')
    search_fields=('name','slug')
    inlines=[EndpointInline]
@admin.register(APIKey)
class KeyAdmin(admin.ModelAdmin):
    exclude=('digest',)
    readonly_fields=('user','name','prefix','scope','created','expires','environment','allowed_ips','allowed_origins')
    list_display=('name','user','prefix','revoked','expires')
    def has_add_permission(self,request): return False
@admin.register(Webhook)
class WebhookAdmin(admin.ModelAdmin):
    exclude=('secret_version',)
    readonly_fields=('user','name','url','events','created')
    def has_add_permission(self,request): return False
@admin.register(Usage,Audit,MonitorCheck,Delivery)
class HistoryAdmin(admin.ModelAdmin):
    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False
admin.site.register([SavedRequest,Collection,Incident])
