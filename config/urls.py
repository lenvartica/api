from hub import schema
from django.contrib import admin
from django.urls import path
from hub import views as v
urlpatterns=[path('',v.page),path('apis/',v.page,{'section':'directory'}),path('docs/',v.page,{'section':'docs'}),path('playground/',v.page,{'section':'playground'}),path('status/',v.page,{'section':'status'}),path('security/',v.page,{'section':'security'}),path('register/',v.signup),path('login/',v.signin),path('logout/',v.signout),path('dashboard/',v.dashboard),path('workspace/save/',v.save_request),path('control/',admin.site.urls),path('v1/health',v.health),path('v1/status',v.status),path('v1/apis',v.registry),path('v1/apis/<slug:slug>',v.registry),path('v1/account',v.account),path('v1/usage',v.usage),path('v1/docs',schema.openapi)]

from hub import workspace as w, api_management as a
urlpatterns += [
path('workspace/apis/',w.apis),path('workspace/apis/<int:pk>/',w.apis),path('workspace/apis/<int:pk>/endpoints/',w.endpoint),path('workspace/endpoints/<int:pk>/delete/',w.endpoint_delete),
path('workspace/analytics/',w.analytics),path('workspace/collections/',w.collections),path('workspace/webhooks/',w.webhooks),path('workspace/security/',w.security),path('workspace/monitoring/',w.monitoring),
path('v1/auth/register',a.register),path('v1/auth/login',a.signin),path('v1/auth/logout',a.signout),path('v1/keys',a.keys),path('v1/keys/<int:pk>',a.keys),path('v1/keys/<int:pk>/rotate',a.rotate),
path('v1/analytics',a.analytics),path('v1/monitoring',a.monitoring),path('v1/tools/uuid',a.uuid_tool),path('v1/tools/echo',a.echo),
]

urlpatterns += [path('v1/auth/csrf',schema.csrf),path('robots.txt',schema.robots),path('sitemap.xml',schema.sitemap)]
urlpatterns += [path('internal/identity',a.edge_identity)]
urlpatterns += [path('operations/',w.operations)]

# Temporary diagnostics: when DECAN_DEBUG_ERRORS=1 the 500 page shows the Python traceback.
handler500 = 'config.urls.server_error'
def server_error(request):
    import sys, traceback, os
    from django.http import HttpResponse
    flag = os.environ.get('DECAN_DEBUG_ERRORS', '')
    try:
        from workers import env
        flag = flag or str(getattr(env, 'DECAN_DEBUG_ERRORS', '') or '')
    except Exception:
        pass
    if flag == '1':
        return HttpResponse(''.join(traceback.format_exception(*sys.exc_info())), status=500, content_type='text/plain')
    return HttpResponse('<h1>Server Error (500)</h1>', status=500)
