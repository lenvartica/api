from django.contrib import admin
from .models import API,APIKey,Usage,Audit,SavedRequest
admin.site.site_header='DECAN KONNECT · Administration'
admin.site.register(API)
@admin.register(APIKey)
class KeyAdmin(admin.ModelAdmin):
    exclude=('digest',)
    readonly_fields=('user','name','prefix','scope','created','expires')
    def has_add_permission(self,request): return False
admin.site.register(Usage)
admin.site.register(Audit)
admin.site.register(SavedRequest)
