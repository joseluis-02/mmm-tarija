
from __future__ import annotations

from .base import *

# ---------------------------------------------------------------------
# PRODUCTION
# ---------------------------------------------------------------------

DEBUG = False

# ---------------------------------------------------------------------
# HOSTS AND CSRF
# ---------------------------------------------------------------------

ALLOWED_HOSTS = [
    host.strip()
    for host in ENVIRONMENT.get("ALLOWED_HOSTS", "").split(",")
    if host.strip()
]

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in ENVIRONMENT.get(
        "CSRF_TRUSTED_ORIGINS", ""
    ).split(",")
    if origin.strip()
]

if not ALLOWED_HOSTS:
    raise ValueError(
        "ALLOWED_HOSTS debe contener al menos un dominio."
    )

if not CSRF_TRUSTED_ORIGINS:
    raise ValueError(
        "CSRF_TRUSTED_ORIGINS debe contener al menos un origen."
    )

# ---------------------------------------------------------------------
# SECURITY
# ---------------------------------------------------------------------

# Nginx termina HTTPS y reenvía las solicitudes a Gunicorn.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SECURE_SSL_REDIRECT = True

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

SECURE_CONTENT_TYPE_NOSNIFF = True

SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

X_FRAME_OPTIONS = "DENY"

# Activar HSTS después de verificar HTTPS.
SECURE_HSTS_SECONDS = int(
    ENVIRONMENT.get("SECURE_HSTS_SECONDS", 0)
)

SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False

# ---------------------------------------------------------------------
# DATABASE
# ---------------------------------------------------------------------

DATABASES["default"].update(
    {
        "CONN_MAX_AGE": 60,
        "CONN_HEALTH_CHECKS": True,
    }
)

# ---------------------------------------------------------------------
# EMAIL
# ---------------------------------------------------------------------

EMAIL_BACKEND = "apps.core.email.backends.ses.SESBackend"

# ---------------------------------------------------------------------
# STATIC FILES
# ---------------------------------------------------------------------

# STATIC_URL, STATICFILES_DIRS y STATIC_ROOT
# se heredan desde base.py.

# ---------------------------------------------------------------------
# MEDIA FILES
# ---------------------------------------------------------------------

# El almacenamiento S3 se configurará mediante el backend
# de almacenamiento correspondiente.
# No utilizar almacenamiento local como solución definitiva
# para los archivos multimedia de producción.

# ---------------------------------------------------------------------
# CACHE
# ---------------------------------------------------------------------

# Redis utiliza la configuración heredada desde base.py.

# ---------------------------------------------------------------------
# LOGGING
# ---------------------------------------------------------------------

# Gunicorn y systemd gestionarán la captura de stdout/stderr.

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": (
                "{levelname} {asctime} {name} "
                "{process:d} {thread:d} {message}"
            ),
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

# ---------------------------------------------------------------------
# PRODUCTION VALIDATION
# ---------------------------------------------------------------------

if DEBUG:
    raise ValueError(
        "DEBUG no puede estar habilitado en producción."
    )
