
from __future__ import annotations

from .base import *

# ---------------------------------------------------------------------
# DEVELOPMENT - DIGITAL OCEAN
# ---------------------------------------------------------------------

DEBUG = False

# ---------------------------------------------------------------------
# HOSTS AND CSRF
# ---------------------------------------------------------------------

ALLOWED_HOSTS = ENVIRONMENT["ALLOWED_HOSTS"]

CSRF_TRUSTED_ORIGINS = ENVIRONMENT["CSRF_TRUSTED_ORIGINS"]

# ---------------------------------------------------------------------
# SECURITY
# ---------------------------------------------------------------------

# Acceso temporal mediante HTTP, sin dominio ni certificado SSL.
SECURE_SSL_REDIRECT = False

SESSION_COOKIE_SECURE = False

CSRF_COOKIE_SECURE = False

# Protección adicional de cookies.
SESSION_COOKIE_HTTPONLY = True

CSRF_COOKIE_HTTPONLY = False

# Evita que el navegador interprete incorrectamente el contenido.
SECURE_CONTENT_TYPE_NOSNIFF = True

# Protección contra inclusión de la página en marcos externos.
X_FRAME_OPTIONS = "DENY"

# ---------------------------------------------------------------------
# EMAIL
# ---------------------------------------------------------------------

# Envío real de correos mediante Amazon SES.
EMAIL_BACKEND = "apps.core.email.backends.ses.SESBackend"

# ---------------------------------------------------------------------
# STATIC FILES
# ---------------------------------------------------------------------

# Los archivos estáticos serán recopilados mediante collectstatic.
# Nginx se encargará de servirlos.

STATIC_URL = "/static/"

# ---------------------------------------------------------------------
# MEDIA FILES
# ---------------------------------------------------------------------

# Almacenamiento local temporal para el entorno de desarrollo.
MEDIA_URL = "/media/"

# MEDIA_ROOT se hereda de base.py.
# Nginx servirá los archivos multimedia.
# En producción se configurará AWS S3.

# ---------------------------------------------------------------------
# LOGGING
# ---------------------------------------------------------------------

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