import hashlib
from datetime import timedelta
from django.test import TestCase,Client
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import API,APIKey,Usage
class PlatformTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_user('developer',password='StrongDevelopmentPassword123!')
        self.other=get_user_model().objects.create_user('other',password='OtherStrongPassword123!')
        self.key=APIKey.objects.create(user=self.user,name='Test',prefix='dk_test_',digest=hashlib.sha256(b'test-secret').hexdigest(),expires=timezone.now()+timedelta(days=1))
        API.objects.create(name='Health',slug='health',description='Health check',path='/v1/health')
    def test_public_pages(self):
        for path in ['/','/apis/','/docs/','/status/','/security/','/playground/','/login/','/register/']:
            self.assertEqual(self.client.get(path).status_code,200,path)
    def test_public_endpoints(self):
        for path in ['/v1/health','/v1/status','/v1/apis','/v1/apis/health','/v1/docs']:
            self.assertEqual(self.client.get(path).status_code,200,path)
    def test_private_endpoints(self):
        for path in ['/v1/account','/v1/usage']:
            self.assertEqual(self.client.get(path).status_code,401)
            self.assertEqual(self.client.get(path,HTTP_AUTHORIZATION='Bearer test-secret').status_code,200)
    def test_invalid_revoked_expired(self):
        self.assertEqual(self.client.get('/v1/account',HTTP_AUTHORIZATION='Bearer wrong').status_code,401)
        self.key.revoked=True;self.key.save()
        self.assertEqual(self.client.get('/v1/account',HTTP_AUTHORIZATION='Bearer test-secret').status_code,401)
        self.key.revoked=False;self.key.expires=timezone.now()-timedelta(seconds=1);self.key.save()
        self.assertEqual(self.client.get('/v1/account',HTTP_AUTHORIZATION='Bearer test-secret').status_code,401)
    def test_key_lifecycle(self):
        self.client.force_login(self.user)
        response=self.client.post('/dashboard/',{'action':'create','name':'Example'})
        secret=response.context['secret'];self.assertTrue(secret.startswith('dk_test_'))
        self.assertFalse(APIKey.objects.filter(digest=secret).exists())
        self.assertEqual(self.client.get('/v1/account',HTTP_AUTHORIZATION='Bearer '+secret).status_code,200)
        created=APIKey.objects.get(name='Example')
        response=self.client.post('/dashboard/',{'action':'rotate','id':created.id});self.assertTrue(response.context['secret'])
        created.refresh_from_db();self.assertTrue(created.revoked)
        self.assertIsNone(self.client.get('/dashboard/').context['secret'])
    def test_owner_permissions(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.post('/dashboard/',{'action':'revoke','id':self.key.id}).status_code,404)
        self.assertEqual(self.client.get('/control/').status_code,302)
    def test_csrf(self):
        client=Client(enforce_csrf_checks=True);client.force_login(self.user)
        self.assertEqual(client.post('/dashboard/',{'action':'create'}).status_code,403)
    def test_usage_recording(self):
        self.client.get('/v1/account',HTTP_AUTHORIZATION='Bearer test-secret')
        self.assertEqual(Usage.objects.filter(user=self.user,key=self.key,status=200).count(),1)
    def test_quota(self):
        Usage.objects.bulk_create([Usage(user=self.user,path='/v1/account',method='GET',status=200,milliseconds=1) for _ in range(60)])
        response=self.client.get('/v1/account',HTTP_AUTHORIZATION='Bearer test-secret')
        self.assertEqual(response.status_code,429);self.assertIn('Retry-After',response)
    def test_save_restrictions(self):
        self.client.force_login(self.user)
        for path in ['http://localhost/','https://example.com/','/control/']:
            self.assertEqual(self.client.post('/workspace/save/',{'path':path}).status_code,400)
        self.assertEqual(self.client.post('/workspace/save/',{'path':'/v1/health'}).status_code,200)
    def test_methods_and_missing(self):
        self.assertEqual(self.client.post('/v1/health').status_code,405)
        self.assertEqual(self.client.get('/v1/apis/missing').status_code,404)
        self.assertEqual(self.client.get('/dashboard/').status_code,302)
    def test_csv(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get('/dashboard/?export=csv')['Content-Type'],'text/csv')
    def test_registration_login_logout(self):
        response=self.client.post('/register/',{'username':'newdev','password1':'ComplexNewPassword2244!','password2':'ComplexNewPassword2244!'})
        self.assertEqual(response.status_code,302)
        self.assertEqual(self.client.post('/logout/').status_code,302)
        self.assertEqual(self.client.post('/login/',{'username':'newdev','password':'ComplexNewPassword2244!'}).status_code,302)
    def test_headers(self):
        response=self.client.get('/v1/health');self.assertIn('X-Request-ID',response);self.assertIn('Content-Security-Policy',response)

class ExtendedPlatformTests(TestCase):
    def setUp(self):
        PlatformTests.setUp(self)
        self.client.force_login(self.user)
    def test_workspace_pages(self):
        for path in ['/workspace/apis/','/workspace/analytics/','/workspace/collections/','/workspace/webhooks/','/workspace/security/','/workspace/monitoring/']:
            self.assertEqual(self.client.get(path).status_code,200,path)
    def test_api_submission_private(self):
        response=self.client.post('/workspace/apis/',{'name':'My API','slug':'mine','description':'Developer submission','category':'Tools','version':'v1','path':'/v1/test','method':'GET','rate_limit':60,'free_access':'on'})
        self.assertEqual(response.status_code,302)
        api=API.objects.get(slug='mine');self.assertFalse(api.published);self.assertEqual(api.owner,self.user)
        self.assertEqual(self.client.get('/v1/apis/mine').status_code,404)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(f'/workspace/apis/{api.pk}/').status_code,404)
    def test_endpoint_submission(self):
        api=API.objects.create(name='Own',slug='own',owner=self.user,path='/v1/own',published=False)
        response=self.client.post(f'/workspace/apis/{api.pk}/endpoints/',{'method':'GET','path':'/hello','summary':'Hello','parameters':'[]','request_schema':'{}','response_example':'{"ok":true}'})
        self.assertEqual(response.status_code,302);self.assertEqual(api.endpoints.count(),1)
    def test_json_keys_and_readonly_boundary(self):
        response=self.client.post('/v1/keys',data='{"name":"JSON key","environment":"live"}',content_type='application/json')
        self.assertEqual(response.status_code,201);data=response.json();self.assertTrue(data['secret'].startswith('dk_live_'))
        self.assertNotIn('secret',str(self.client.get('/v1/keys').json()))
        self.assertEqual(self.client.post('/v1/keys',data='{}',content_type='application/json',HTTP_AUTHORIZATION='Bearer test-secret').status_code,403)
        self.assertEqual(self.client.delete('/v1/keys/'+str(data['id'])).status_code,200)
    def test_json_input_errors(self):
        for body in ['{','[]','null']:
            self.assertEqual(self.client.post('/v1/keys',data=body,content_type='application/json').status_code,400)
        self.assertEqual(self.client.post('/v1/keys',data='{"expires_in_days":999}',content_type='application/json').status_code,400)
    def test_key_restrictions(self):
        self.key.allowed_origins=['https://example.com'];self.key.allowed_ips=['8.8.8.0/24'];self.key.save()
        self.assertEqual(self.client.get('/v1/account',HTTP_AUTHORIZATION='Bearer test-secret').status_code,403)
        self.assertEqual(self.client.get('/v1/account',HTTP_AUTHORIZATION='Bearer test-secret',HTTP_ORIGIN='https://example.com',REMOTE_ADDR='8.8.8.8').status_code,200)
    def test_collection_ownership(self):
        from .models import Collection
        collection=Collection.objects.create(user=self.other,name='Private')
        self.assertEqual(self.client.post('/workspace/collections/',{'action':'delete','id':collection.pk}).status_code,404)
    def test_echo_and_uuid(self):
        for method in ['get','post','put','patch','delete','head']:
            kwargs={} if method in ['get','head'] else {'data':'{"message":"hello"}','content_type':'application/json'}
            self.assertEqual(getattr(self.client,method)('/v1/tools/echo',**kwargs).status_code,200)
        self.assertEqual(self.client.post('/v1/tools/echo',data='{"password":"bad"}',content_type='application/json').status_code,400)
        import uuid
        self.assertEqual(uuid.UUID(self.client.get('/v1/tools/uuid').json()['uuid']).version,4)
    def test_analytics_and_filters(self):
        self.client.get('/v1/account')
        self.assertGreaterEqual(self.client.get('/v1/analytics').json()['summary']['requests'],1)
        self.assertEqual(self.client.get('/v1/analytics?from=bad').status_code,400)
    def test_monitor_check(self):
        from .services.monitoring import check
        api=API.objects.get(slug='health');result=check(api)
        self.assertTrue(result.success);self.assertEqual(result.kind,'in-process')
        api.owner=self.user;api.save()
        with self.assertRaises(ValueError): check(api)
    def test_destination_validation(self):
        from .services.security import destination,DestinationError
        from unittest.mock import patch
        for url in ['http://example.com/','https://127.0.0.1/','https://example.com/?secret=a','https://a:b@example.com/']:
            with self.assertRaises(DestinationError): destination(url)
        with self.settings(WEBHOOK_ALLOWED_HOSTS=['example.com']):
            with patch('socket.getaddrinfo',return_value=[(2,1,6,'',('127.0.0.1',443))]):
                with self.assertRaises(DestinationError): destination('https://example.com/')
    def test_webhook_signature_and_retry(self):
        from .models import Webhook,Delivery
        from .services.webhooks import deliver,signing_secret
        from unittest.mock import patch
        import hmac
        hook=Webhook.objects.create(user=self.user,name='Hook',url='https://example.com/hook',events=['webhook.test'],secret_version='random')
        delivery=Delivery.objects.create(webhook=hook,event='webhook.test',payload={'hello':'world'})
        with patch('hub.services.webhooks.post_json',return_value=204) as post:
            deliver(delivery);self.assertEqual(delivery.status,'delivered')
            url,body,headers=post.call_args.args
            expected=hmac.new(signing_secret(hook).encode(),headers['X-Decan-Timestamp'].encode()+b'.'+body,hashlib.sha256).hexdigest()
            self.assertEqual(headers['X-Decan-Signature'],'sha256='+expected)
        failed=Delivery.objects.create(webhook=hook,event='webhook.test')
        with patch('hub.services.webhooks.post_json',return_value=503): deliver(failed)
        self.assertEqual(failed.status,'failed');self.assertEqual(failed.attempts,1);self.assertGreater(failed.next_attempt,timezone.now())
    def test_webhook_no_foreign_access(self):
        from .models import Webhook
        hook=Webhook.objects.create(user=self.other,name='Private',url='https://example.com/',secret_version='x')
        self.assertEqual(self.client.post('/workspace/webhooks/',{'action':'delete','id':hook.pk}).status_code,404)
    def test_quota_atomic_limit(self):
        from .services.quotas import consume
        self.assertTrue(consume('test',2));self.assertTrue(consume('test',2));self.assertFalse(consume('test',2))
    def test_csrf_json(self):
        client=Client(enforce_csrf_checks=True)
        self.assertEqual(client.post('/v1/auth/login',data='{}',content_type='application/json').status_code,403)
        response=client.get('/v1/auth/csrf');token=response.json()['csrfToken']
        self.assertEqual(client.post('/v1/auth/login',data='{"username":"developer","password":"StrongDevelopmentPassword123!"}',content_type='application/json',HTTP_X_CSRFTOKEN=token).status_code,200)
    def test_crawlers(self):
        self.assertEqual(self.client.get('/robots.txt').status_code,200)
        self.assertContains(self.client.get('/sitemap.xml'),'/docs/')
    def test_staff_operations_permissions(self):
        self.assertEqual(self.client.get('/operations/').status_code,302)
        self.user.is_staff=True;self.user.save()
        response=self.client.get('/operations/');self.assertEqual(response.status_code,200)
        api=API.objects.get(slug='health')
        self.assertEqual(self.client.post('/operations/',{'action':'unpublish','id':api.pk}).status_code,302)
        api.refresh_from_db();self.assertFalse(api.published)
    def test_markdown_sanitization(self):
        from .templatetags.markdown_content import safe_markdown
        html=str(safe_markdown('**hello** <script>alert(1)</script><img src=x onerror=alert(1)> [link](javascript:alert(1))'))
        self.assertIn('<strong>hello</strong>',html);self.assertNotIn('<script',html);self.assertNotIn('onerror',html);self.assertNotIn('href="javascript',html)
    def test_edge_identity_secret(self):
        self.assertEqual(self.client.get('/internal/identity').status_code,404)
        with self.settings(EDGE_SHARED_SECRET='edge-test'):
            self.assertEqual(self.client.get('/internal/identity',HTTP_X_DECAN_EDGE_SECRET='wrong').status_code,404)
            self.assertEqual(self.client.get('/internal/identity',HTTP_X_DECAN_EDGE_SECRET='edge-test').json()['username'],'developer')
    def test_json_rotation(self):
        response=self.client.post('/v1/keys/'+str(self.key.pk)+'/rotate')
        self.assertEqual(response.status_code,201);self.key.refresh_from_db();self.assertTrue(self.key.revoked)
        self.client.force_login(self.other)
        self.assertEqual(self.client.post('/v1/keys/'+str(response.json()['id'])+'/rotate').status_code,404)
    def test_run_jobs_and_retention(self):
        from django.core.management import call_command
        from io import StringIO
        api=API.objects.get(slug='health');api.monitor_enabled=True;api.save()
        row=Usage.objects.create(user=self.user,path='/v1/health',method='GET',status=200,milliseconds=1)
        Usage.objects.filter(pk=row.pk).update(created=timezone.now()-timedelta(days=31))
        call_command('run_jobs',stdout=StringIO())
        self.assertFalse(Usage.objects.filter(pk=row.pk).exists());self.assertEqual(api.checks.count(),1)
    def test_registry_filters(self):
        self.assertEqual(self.client.get('/v1/apis?status=Offline').json()['count'],0)
        self.assertEqual(self.client.get('/v1/apis?q=Health').json()['count'],1)
