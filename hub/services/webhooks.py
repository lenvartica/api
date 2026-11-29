import hashlib,hmac,json,secrets
from datetime import timedelta
from django.conf import settings
from django.utils import timezone
from hub.models import Delivery,Audit
from .security import post_json
EVENTS=['key.created','key.revoked','key.rotated','api.updated','monitor.failed','webhook.test']

def signing_secret(webhook):
    # Derivable secret avoids storing plaintext; protect and back up the application secret.
    return hmac.new(settings.SECRET_KEY.encode(),f'webhook:{webhook.pk}:{webhook.secret_version}'.encode(),hashlib.sha256).hexdigest()

def enqueue(user,event,data):
    from hub.models import Webhook
    for webhook in Webhook.objects.filter(user=user,enabled=True):
        if event in webhook.events: Delivery.objects.create(webhook=webhook,event=event,payload=data)

def deliver(delivery):
    if not delivery.webhook.enabled: return
    if delivery.status=='delivered' or delivery.attempts>=5: return
    delivery.attempts+=1
    stamp=str(int(timezone.now().timestamp()))
    payload=json.dumps({'id':delivery.pk,'event':delivery.event,'created':delivery.created.isoformat(),'data':delivery.payload},separators=(',',':')).encode()
    signature=hmac.new(signing_secret(delivery.webhook).encode(),stamp.encode()+b'.'+payload,hashlib.sha256).hexdigest()
    try:
        code=post_json(delivery.webhook.url,payload,{'Content-Type':'application/json','X-Decan-Timestamp':stamp,'X-Decan-Signature':'sha256='+signature,'X-Decan-Delivery':str(delivery.pk)})
        delivery.response_code=code;delivery.status='delivered' if 200<=code<300 else 'failed';delivery.error='' if delivery.status=='delivered' else 'Non-success HTTP response'
    except Exception:
        delivery.status='failed';delivery.error='Delivery failed or destination blocked'
    delivery.next_attempt=timezone.now()+timedelta(seconds=min(3600,30*2**delivery.attempts))
    delivery.save()
