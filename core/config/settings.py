"""Configuração do processo que publica as vitrines.

DJANGO_SECRET_KEY é obrigatória em produção. Para trabalhar no computador,
defina DJANGO_DEBUG=1 e DJANGO_DEV_SITE com o slug que deseja abrir em
localhost, 127.0.0.1 ou [::1]. As alterações em sites/marcas/ pedem reinício do
processo. STATIC_ROOT escolhe o destino de collectstatic.
"""
import os
import secrets
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from sites.vitrines.registro import carregar_registro

BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.environ.get("DJANGO_DEBUG", "").lower() in {"1", "true", "yes"}
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured("Defina DJANGO_SECRET_KEY para executar em produção.")
    SECRET_KEY = secrets.token_urlsafe(48)

SITES_DIR = BASE_DIR / "sites"
MARCAS_DIR = SITES_DIR / "marcas"
# A release contém apenas a parte pública da pasta de mídias do negócio.
MIDIAS_SITES_DIR = BASE_DIR / "midias" / "sites"
if not MIDIAS_SITES_DIR.is_dir():
    MIDIAS_SITES_DIR = BASE_DIR.parent / "midias" / "sites"
VITRINES = carregar_registro(MARCAS_DIR, raiz_midias=MIDIAS_SITES_DIR, debug=DEBUG,
                             site_local=os.getenv("DJANGO_DEV_SITE"))
ALLOWED_HOSTS = list(VITRINES.por_dominio)

INSTALLED_APPS = ["django.contrib.staticfiles", "sites.vitrines.apps.VitrinesConfig"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
# O proxy local sobrescreve esse cabeçalho antes de encaminhar ao Gunicorn.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [SITES_DIR / "templates"],
        "APP_DIRS": False,
        "OPTIONS": {"context_processors": []},
    }
]
LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = Path(os.environ.get("STATIC_ROOT") or BASE_DIR / "var" / "static")
TEMAS_DIR = SITES_DIR / "static"
STATICFILES_DIRS = [
    TEMAS_DIR,
    *VITRINES.diretorios_estaticos,
    # As primeiras versões das duas demos publicaram o tema sem a marca na URL.
    ("saloes", TEMAS_DIR / "saloes" / "fiodesol"),
    ("confeitarias", TEMAS_DIR / "confeitarias" / "mesa-de-amora"),
]
STATICFILES_FINDERS = [
    "sites.vitrines.estaticos.ArquivosDoProjetoFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
]
