import time
from django.db import transaction,OperationalError
from django.db.models import F
from hub.models import QuotaBucket

def consume(identity,limit,seconds=60):
    # Atomic conditional increment; SQLite write contention fails closed.
    window=int(time.time())//seconds
    try:
        with transaction.atomic():
            bucket,_=QuotaBucket.objects.get_or_create(identity=identity,window=window,defaults={'count':0})
            accepted=QuotaBucket.objects.filter(pk=bucket.pk,count__lt=limit).update(count=F('count')+1)
            return bool(accepted)
    except OperationalError: return False
