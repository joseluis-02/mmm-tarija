
from __future__ import annotations

from .base import *

# ---------------------------------------------------------------------
# DEVELOPMENT
# ---------------------------------------------------------------------

DEBUG = True

ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
]

# ---------------------------------------------------------------------
# EMAIL
# ---------------------------------------------------------------------

# Backend SES para pruebas de envío reales.
EMAIL_BACKEND = "apps.core.email.backends.ses.SESBackend"

# ---------------------------------------------------------------------
# SECURITY
# ---------------------------------------------------------------------

SECURE_SSL_REDIRECT = False

SESSION_COOKIE_SECURE = False

CSRF_COOKIE_SECURE = False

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
