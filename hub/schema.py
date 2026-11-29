from django.http import JsonResponse,HttpResponse
from django.middleware.csrf import get_token
from django.views.decorators.http import require_GET

ROUTES=[
('/v1/health',['get'],'Database health',False),('/v1/status',['get'],'Status labels',False),('/v1/apis',['get'],'Public API registry',False),('/v1/apis/{slug}',['get'],'API metadata',False),('/v1/docs',['get'],'OpenAPI schema',False),('/v1/account',['get'],'Current account',True),('/v1/usage',['get'],'Usage totals',True),('/v1/analytics',['get'],'Filtered usage analytics',True),('/v1/monitoring',['get'],'In-process monitoring history',True),('/v1/keys',['get','post'],'Session key management',True),('/v1/keys/{id}',['delete'],'Revoke own key',True),('/v1/keys/{id}/rotate',['post'],'Rotate own key',True),('/v1/auth/csrf',['get'],'Session CSRF bootstrap',False),('/v1/auth/register',['post'],'Register account',False),('/v1/auth/login',['post'],'Session login',False),('/v1/auth/logout',['post'],'Session logout',True),('/v1/tools/uuid',['get'],'Generate UUIDv4',False),('/v1/tools/echo',['get','post','put','patch','delete','head'],'Bounded JSON echo (no header echo)',False)]
@require_GET
def openapi(request):
    paths={}
    for path,methods,summary,private in ROUTES:
        ops={}
        for method in methods:
            op={'summary':summary,'responses':{str(code):{'description':text} for code,text in [(200,'Success'),(400,'Invalid input'),(401,'Authentication required'),(403,'Forbidden or CSRF failure'),(405,'Unsupported method'),(429,'Quota exceeded')]}}
            if private: op['security']=[{'bearerAuth':[]},{'sessionAuth':[]}]
            if path.startswith('/v1/keys') or path=='/v1/auth/logout': op['security']=[{'sessionAuth':[]}]
            params=[]
            if '{slug}' in path: params.append({'name':'slug','in':'path','required':True,'schema':{'type':'string'}})
            if '{id}' in path: params.append({'name':'id','in':'path','required':True,'schema':{'type':'integer'}})
            if params: op['parameters']=params
            if method in ['post','put','patch'] and not path.endswith(('/rotate','/logout')): op['requestBody']={'content':{'application/json':{'schema':{'type':'object'}}}}
            ops[method]=op
        paths[path]=ops
    return JsonResponse({'openapi':'3.0.3','info':{'title':'DECAN KONNECT API HUB','version':'0.2.0','description':'Session mutations require CSRF. Read-only keys cannot manage accounts. Schema request/response models are preliminary.'},'paths':paths,'components':{'securitySchemes':{'bearerAuth':{'type':'http','scheme':'bearer'},'sessionAuth':{'type':'apiKey','in':'cookie','name':'sessionid'}}}})
@require_GET
def csrf(request):
    response=JsonResponse({'csrfToken':get_token(request)});response['Cache-Control']='no-store';return response
@require_GET
def robots(request): return HttpResponse('User-agent: *\nDisallow: /dashboard/\nDisallow: /workspace/\nDisallow: /control/\nSitemap: https://api.decankonnect.co.ke/sitemap.xml\n',content_type='text/plain')
@require_GET
def sitemap(request):
    return HttpResponse('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>https://api.decankonnect.co.ke'+path+'</loc></url>' for path in ['/','/apis/','/docs/','/status/','/security/'])+'</urlset>',content_type='application/xml')
