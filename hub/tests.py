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
