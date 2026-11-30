import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY','local-development-only-not-for-production')
DEBUG = os.environ.get('DECAN_ENV','development') != 'production'
if not DEBUG and os.environ.get('CLOUDFLARE_RUNTIME') != '1' and SECRET_KEY == 'local-development-only-not-for-production':
    raise RuntimeError('Set DJANGO_SECRET_KEY for production')
ALLOWED_HOSTS = ['localhost','127.0.0.1','testserver','.e2b.app','api.decankonnect.co.ke']
CSRF_TRUSTED_ORIGINS = ['https://*.e2b.app','https://api.decankonnect.co.ke']
INSTALLED_APPS = ['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','hub']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware','hub.middleware.RecordUsage','hub.middleware.AbuseProtection']
ROOT_URLCONF = 'config.urls'
TEMPLATES = [{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
DATABASES = {'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3'}}
AUTH_PASSWORD_VALIDATORS = [{'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator'},{'NAME':'django.contrib.auth.password_validation.CommonPasswordValidator'},{'NAME':'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'}]
STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
USE_TZ = True
TIME_ZONE = 'Africa/Nairobi'
LOGIN_URL = '/login/'
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_SSL_REDIRECT = not DEBUG
X_FRAME_OPTIONS = 'DENY'
if os.environ.get('CLOUDFLARE_RUNTIME') == '1':
    from workers import env
    import secrets as _secrets
    # Missing secret must not crash import (Cloudflare imports the worker during deploy validation).
    # Fallback is random per isolate: safe but sessions will not persist. Set DJANGO_SECRET_KEY as a Worker secret.
    SECRET_KEY = getattr(env,'DJANGO_SECRET_KEY','') or _secrets.token_urlsafe(50)
    _hosts = [h.strip() for h in str(getattr(env,'DECAN_ALLOWED_HOSTS','') or '').split(',') if h.strip()]
    _origins = [o.strip() for o in str(getattr(env,'DECAN_CSRF_TRUSTED_ORIGINS','') or '').split(',') if o.strip()]
    ALLOWED_HOSTS = ALLOWED_HOSTS + _hosts
    CSRF_TRUSTED_ORIGINS = CSRF_TRUSTED_ORIGINS + _origins
    DATABASES = {'default':{'ENGINE':'django_cf.db.backends.d1','CLOUDFLARE_BINDING':'DB'}}
WEBHOOK_ALLOWED_HOSTS = [h.strip().lower() for h in os.environ.get('WEBHOOK_ALLOWED_HOSTS','').split(',') if h.strip()]
DATA_UPLOAD_MAX_MEMORY_SIZE = 262144
SESSION_COOKIE_AGE = 43200
SESSION_COOKIE_SAMESITE = 'Lax'
EDGE_SHARED_SECRET = os.environ.get('EDGE_SHARED_SECRET','')
if os.environ.get('CLOUDFLARE_RUNTIME') == '1':
    EDGE_SHARED_SECRET = getattr(env,'EDGE_SHARED_SECRET','')

# Explicit host configuration for staging/custom domains; never use '*'.
_host_config = os.environ.get('DECAN_ALLOWED_HOSTS', '')
_origin_config = os.environ.get('DECAN_CSRF_TRUSTED_ORIGINS', '')
if os.environ.get('CLOUDFLARE_RUNTIME') == '1':
    _host_config = getattr(env, 'DECAN_ALLOWED_HOSTS', _host_config)
    _origin_config = getattr(env, 'DECAN_CSRF_TRUSTED_ORIGINS', _origin_config)
if _host_config:
    ALLOWED_HOSTS = [h.strip() for h in _host_config.split(',') if h.strip()]
if _origin_config:
    CSRF_TRUSTED_ORIGINS = [h.strip() for h in _origin_config.split(',') if h.strip()]

# Send errors (with tracebacks) to the Worker log so they show in Cloudflare Logs.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'loggers': {
        'django.request': {'handlers': ['console'], 'level': 'ERROR', 'propagate': False},
        'django.security': {'handlers': ['console'], 'level': 'WARNING', 'propagate': False},
    },
}

if os.environ.get('CLOUDFLARE_RUNTIME') == '1':
    # Pyodide has no tz database (no 'tzdata' package), so zoneinfo.ZoneInfo('Africa/Nairobi') fails.
    # Nairobi is a fixed UTC+03:00 with no daylight saving, so use a fixed-offset timezone instead.
    import datetime as _dt, functools as _ft
    from django.utils import timezone as _tz
    @_ft.lru_cache()
    def _default_tz():
        return _dt.timezone(_dt.timedelta(hours=3), 'EAT')
    _tz.get_default_timezone = _default_tz

if os.environ.get('CLOUDFLARE_RUNTIME') == '1':
    # hashlib.pbkdf2_hmac does not exist on Pyodide; use the pure-Python hasher for new passwords.
    PASSWORD_HASHERS = ['hub.hashers.PurePBKDF2Hasher']
