from django.contrib import admin
from django.urls import path
from hub import views as v
urlpatterns=[path('',v.page),path('apis/',v.page,{'section':'directory'}),path('docs/',v.page,{'section':'docs'}),path('playground/',v.page,{'section':'playground'}),path('status/',v.page,{'section':'status'}),path('security/',v.page,{'section':'security'}),path('register/',v.signup),path('login/',v.signin),path('logout/',v.signout),path('dashboard/',v.dashboard),path('workspace/save/',v.save_request),path('control/',admin.site.urls),path('v1/health',v.health),path('v1/status',v.status),path('v1/apis',v.registry),path('v1/apis/<slug:slug>',v.registry),path('v1/account',v.account),path('v1/usage',v.usage),path('v1/docs',v.docs_json)]
