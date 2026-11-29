from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from hub.models import API,Delivery,Usage,Audit,QuotaBucket
from hub.services.monitoring import check
from hub.services.webhooks import deliver,enqueue
class Command(BaseCommand):
    help='Run opted-in in-process checks, due webhook deliveries and 30-day log retention. Schedule externally.'
    def handle(self,*args,**options):
        checks=0;deliveries=0
        for api in API.objects.filter(monitor_enabled=True,owner__isnull=True):
            previous=api.checks.order_by('-created').first()
            try: result=check(api);checks+=1
            except ValueError: continue
            if not result.success and (not previous or previous.success):
                # No operational alert is claimed unless an owner's webhook has been configured.
                self.stderr.write(f'Check failed for API {api.pk}')
        for delivery in Delivery.objects.filter(status__in=['pending','failed'],attempts__lt=5,next_attempt__lte=timezone.now()).select_related('webhook')[:100]:
            deliver(delivery);deliveries+=1
        cutoff=timezone.now()-timedelta(days=30)
        Usage.objects.filter(created__lt=cutoff).delete()
        Audit.objects.filter(created__lt=cutoff).delete()
        QuotaBucket.objects.filter(window__lt=int(timezone.now().timestamp())//60-2880).delete()
        self.stdout.write(f'{checks} checks, {deliveries} delivery attempts; 30-day usage/audit retention applied')
