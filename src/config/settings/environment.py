from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------
# ENVIRONMENT
# ---------------------------------------------------------------------

DJANGO_ENV = os.environ.get(
    "DJANGO_ENV",
    "local",
).strip().lower()

SUPPORTED_ENVIRONMENTS = {
    "local",
    "dev",
    "prod",
}


if DJANGO_ENV not in SUPPORTED_ENVIRONMENTS:
    raise ValueError(
        f"Entorno no válido: {DJANGO_ENV}. "
        f"Entornos permitidos: {', '.join(sorted(SUPPORTED_ENVIRONMENTS))}."
    )


# ---------------------------------------------------------------------
# PATHS
# ---------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[3]

PROJECT_ROOT = BASE_DIR.parent

SECRETS_DIR = PROJECT_ROOT / "secrets"

SECRETS_FILE = SECRETS_DIR / f"secret-{DJANGO_ENV}.json"


# ---------------------------------------------------------------------
# REQUIRED CONFIGURATION
# ---------------------------------------------------------------------

REQUIRED_KEYS = {
    "SECRET_KEY",
    "DB_ENGINE",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
    "DB_HOST",
    "DB_PORT",
    "ALLOWED_HOSTS",
    "CSRF_TRUSTED_ORIGINS",
}


# ---------------------------------------------------------------------
# VALIDATION
# ---------------------------------------------------------------------

def validate_string(
    environment: dict[str, Any],
    key: str,
) -> None:
    """Validar que una configuración sea una cadena no vacía."""

    value = environment.get(key)

    if not isinstance(value, str) or not value.strip():
        raise ValueError(
            f"La configuración {key} debe ser una cadena no vacía."
        )


def validate_string_list(
    environment: dict[str, Any],
    key: str,
) -> None:
    """Validar que una configuración sea una lista de cadenas."""

    value = environment.get(key)

    if not isinstance(value, list) or not value:
        raise ValueError(
            f"La configuración {key} debe ser una lista no vacía."
        )

    if any(
        not isinstance(item, str) or not item.strip()
        for item in value
    ):
        raise ValueError(
            f"Todos los elementos de {key} deben ser cadenas no vacías."
        )

    if len(value) != len(set(value)):
        raise ValueError(
            f"La configuración {key} contiene valores duplicados."
        )


def validate_port(
    environment: dict[str, Any],
    key: str,
) -> None:
    """Validar que un puerto sea un número válido."""

    value = environment.get(key)

    if isinstance(value, bool):
        raise ValueError(
            f"La configuración {key} debe ser un puerto válido."
        )

    try:
        port = int(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"La configuración {key} debe ser un puerto válido."
        ) from None

    if not 1 <= port <= 65535:
        raise ValueError(
            f"La configuración {key} debe estar entre 1 y 65535."
        )

    environment[key] = str(port)


def validate_environment(
    environment: dict[str, Any],
) -> None:
    """Validar la estructura y los valores de configuración."""

    missing_keys = REQUIRED_KEYS.difference(environment)

    if missing_keys:
        raise ValueError(
            "Faltan configuraciones obligatorias: "
            + ", ".join(sorted(missing_keys))
        )

    string_keys = {
        "SECRET_KEY",
        "DB_ENGINE",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
        "DB_HOST",
    }

    for key in string_keys:
        validate_string(environment, key)

    validate_port(environment, "DB_PORT")

    validate_string_list(
        environment,
        "ALLOWED_HOSTS",
    )

    validate_string_list(
        environment,
        "CSRF_TRUSTED_ORIGINS",
    )


# ---------------------------------------------------------------------
# LOAD CONFIGURATION
# ---------------------------------------------------------------------

def load_environment() -> dict[str, Any]:
    """Cargar y validar la configuración del entorno actual."""

    if not SECRETS_FILE.is_file():
        raise FileNotFoundError(
            f"No se encontró el archivo de configuración: {SECRETS_FILE}"
        )

    try:
        with SECRETS_FILE.open(
            "r",
            encoding="utf-8",
        ) as file:
            environment = json.load(file)

    except json.JSONDecodeError as exc:
        raise ValueError(
            f"El archivo de configuración contiene JSON inválido: "
            f"{SECRETS_FILE}"
        ) from exc

    if not isinstance(environment, dict):
        raise ValueError(
            "El archivo de configuración debe contener un objeto JSON."
        )

    validate_environment(environment)

    return environment