
from __future__ import annotations

from pathlib import Path
from urllib.parse import quote

from .environment import load_environment

# ---------------------------------------------------------------------
# PATHS
# ---------------------------------------------------------------------

# Directorio raíz del repositorio (donde está manage.py).
BASE_DIR = Path(__file__).resolve().parents[3]

# Directorio raíz del entorno de desarrollo o producción.
PROJECT_ROOT = BASE_DIR.parent

# Directorio del código fuente.
SRC_DIR = BASE_DIR / "src"

# Directorio de plantillas globales.
TEMPLATES_DIR = BASE_DIR / "templates"

# Directorios de recursos externos al repositorio.
STATIC_DIR = BASE_DIR / "static"
STATICFILES_DIR = PROJECT_ROOT / "staticfiles"
MEDIA_DIR = PROJECT_ROOT / "media"

# ---------------------------------------------------------------------
# ENVIRONMENT
# ---------------------------------------------------------------------

ENVIRONMENT = load_environment()

SECRET_KEY = ENVIRONMENT["SECRET_KEY"]

# ---------------------------------------------------------------------
# SERVICES
# ---------------------------------------------------------------------

# Tiempo máximo de conservación de servicios especiales, expresado en horas.
SPECIAL_SERVICE_RETENTION_HOURS = int(
    ENVIRONMENT.get("SPECIAL_SERVICE_RETENTION_HOURS", 24)
)

if SPECIAL_SERVICE_RETENTION_HOURS <= 0:
    raise ValueError(
        "SPECIAL_SERVICE_RETENTION_HOURS debe ser mayor que cero."
    )

# ---------------------------------------------------------------------
# APPLICATIONS
# ---------------------------------------------------------------------

DJANGO_APPS = (
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
)

THIRD_PARTY_APPS = ()

LOCAL_APPS = (
    "apps.core",
    "apps.churches",
    "apps.pages",
    "apps.services",
    "apps.users",
    "apps.memberships",
    "apps.announcements",
)

INSTALLED_APPS = (
    DJANGO_APPS
    + THIRD_PARTY_APPS
    + LOCAL_APPS
)

# ---------------------------------------------------------------------
# MIDDLEWARE
# ---------------------------------------------------------------------

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# ---------------------------------------------------------------------
# URLS AND APPLICATION
# ---------------------------------------------------------------------

ROOT_URLCONF = "config.urls"

WSGI_APPLICATION = "config.wsgi.application"

ASGI_APPLICATION = "config.asgi.application"

# ---------------------------------------------------------------------
# TEMPLATES
# ---------------------------------------------------------------------

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            TEMPLATES_DIR,
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                # Por defecto
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                # Agregado
                "apps.pages.context_processors.announcements_context",
            ],
        },
    },
]

# ---------------------------------------------------------------------
# AUTHENTICATION
# ---------------------------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]

# ---------------------------------------------------------------------
# INTERNATIONALIZATION
# ---------------------------------------------------------------------

LANGUAGE_CODE = "es-BO"

TIME_ZONE = "America/La_Paz"

USE_I18N = True

USE_TZ = True

# ---------------------------------------------------------------------
# STATIC FILES
# ---------------------------------------------------------------------

STATIC_URL = "static/"

# Directorios originales de archivos estáticos.
STATICFILES_DIRS = [
    STATIC_DIR,
]

# Destino de collectstatic.
STATIC_ROOT = STATICFILES_DIR

# ---------------------------------------------------------------------
# MEDIA FILES
# ---------------------------------------------------------------------

MEDIA_URL = "media/"

# Almacenamiento local para desarrollo.
# En producción se configurará AWS S3.
MEDIA_ROOT = MEDIA_DIR

# ---------------------------------------------------------------------
# DATABASE
# ---------------------------------------------------------------------

DATABASES = {
    "default": {
        "ENGINE": ENVIRONMENT["DB_ENGINE"],
        "NAME": ENVIRONMENT["DB_NAME"],
        "USER": ENVIRONMENT["DB_USER"],
        "PASSWORD": ENVIRONMENT["DB_PASSWORD"],
        "HOST": ENVIRONMENT["DB_HOST"],
        "PORT": ENVIRONMENT["DB_PORT"],
        "CONN_MAX_AGE": 60,
    },
}

# EMAIL
DEFAULT_FROM_EMAIL = ENVIRONMENT.get(
    "AWS_SES_FROM_EMAIL",
    "no-responder@mirefugio.app",
)

EMAIL_SENDER_NAME = ENVIRONMENT.get(
    "EMAIL_SENDER_NAME",
    "MMM Tarija",
)

SERVER_EMAIL = DEFAULT_FROM_EMAIL

# ---------------------------------------------------------------------
# AMAZON SES
# ---------------------------------------------------------------------

AWS_SES_REGION = ENVIRONMENT.get(
    "AWS_SES_REGION",
    "us-east-1",
)

AWS_SES_CONFIGURATION_SET = ENVIRONMENT.get(
    "AWS_SES_CONFIGURATION_SET",
    "",
)

# ---------------------------------------------------------------------
# DEFAULTS
# ---------------------------------------------------------------------

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "users.User"

# ---------------------------------------------------------------------
# CACHE - REDIS
# ---------------------------------------------------------------------

REDIS_HOST = ENVIRONMENT.get("REDIS_HOST", "127.0.0.1")
REDIS_PORT = int(ENVIRONMENT.get("REDIS_PORT", 6379))
REDIS_DB = int(ENVIRONMENT.get("REDIS_DB", 5))
REDIS_PASSWORD = ENVIRONMENT.get("REDIS_PASSWORD") or None

if not 0 <= REDIS_DB <= 15:
    raise ValueError("REDIS_DB debe estar entre 0 y 15.")

if not 1 <= REDIS_PORT <= 65535:
    raise ValueError("REDIS_PORT no es válido.")

REDIS_AUTH = (
    f":{quote(REDIS_PASSWORD, safe='')}@"
    if REDIS_PASSWORD
    else ""
)

REDIS_URL = (
    f"redis://{REDIS_AUTH}"
    f"{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
)

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": REDIS_URL,
        "KEY_PREFIX": "mmm_tarija",
        "TIMEOUT": 300,
        "OPTIONS": {
            "socket_connect_timeout": 5,
            "socket_timeout": 5,
            "health_check_interval": 30,
        },
    },
}

# ---------------------------------------------------------------------
# AUTHENTICATION - OTP
# ---------------------------------------------------------------------

OTP_LENGTH = 6

OTP_EXPIRATION_SECONDS = 300

OTP_MAX_ATTEMPTS = 5

OTP_RESEND_INTERVAL_SECONDS = 60

OTP_EMAIL_RATE_LIMIT = 5

OTP_EMAIL_RATE_WINDOW_SECONDS = 3600

OTP_IP_RATE_LIMIT = 10

OTP_IP_RATE_WINDOW_SECONDS = 3600