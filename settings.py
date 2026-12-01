import os
from django.core.exceptions import ImproperlyConfigured


DEBUG = os.getenv("DJANGO_DEBUG", "False").lower() == "true"
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured("DJANGO_SECRET_KEY must be configured")
    SECRET_KEY = "local-development-only"

ROOT_URLCONF = "main"
WSGI_APPLICATION = "wsgi.application"
INSTALLED_APPS = []
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
]

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver").split(",")
    if host.strip()
]
app_service_hostname = os.getenv("WEBSITE_HOSTNAME")
if app_service_hostname:
    ALLOWED_HOSTS.append(app_service_hostname)

CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]
