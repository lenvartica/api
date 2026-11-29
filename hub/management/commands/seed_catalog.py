from django.core.management.base import BaseCommand
from hub.models import API
class Command(BaseCommand):
    help='Add actual first-party endpoint definitions without overwriting existing entries.'
    def handle(self,*args,**kwargs):
        rows=[('Platform health','health','Database health and application version.','Infrastructure','/v1/health',False),('API registry','registry','Discover published APIs with filters and pagination.','Developer tools','/v1/apis',False),('Service status','status','Lifecycle labels and recorded in-process check results.','Infrastructure','/v1/status',False),('Developer account','account','Read your authenticated account identity.','Account','/v1/account',True),('Usage totals','usage','Recorded request totals, errors and latency.','Account','/v1/usage',True),('OpenAPI schema','schema','Machine-readable implemented route reference.','Developer tools','/v1/docs',False),('Request analytics','analytics','Date and endpoint-filtered request analytics.','Account','/v1/analytics',True),('Monitor history','monitoring','Actual in-process check history.','Infrastructure','/v1/monitoring',True),('UUID generator','uuid','Generate a cryptographically random UUIDv4.','Utilities','/v1/tools/uuid',False)]
        for name,slug,description,category,path,auth in rows:
            API.objects.get_or_create(slug=slug,defaults={'name':name,'description':description,'category':category,'path':path,'authentication':auth})
        self.stdout.write('First-party catalog seeded without overwrites.')
