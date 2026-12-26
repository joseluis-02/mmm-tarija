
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

# Directorio raíz del proyecto (app).
BASE_DIR = Path(__file__).resolve().parents[3]

# Directorio raíz de desarrollo o producción.
PROJECT_ROOT = BASE_DIR.parent

# Directorio de secretos, fuera del repositorio.
SECRETS_DIR = PROJECT_ROOT / "secrets"


# ---------------------------------------------------------------------
# ENVIRONMENT LOADER
# ---------------------------------------------------------------------

def load_environment() -> dict[str, Any]:
    """
    Cargar y validar la configuración del entorno activo.
    """

    secrets_file = SECRETS_DIR / f"secret-{DJANGO_ENV}.json"

    if not secrets_file.is_file():
        raise FileNotFoundError(
            f"No existe el archivo de configuración: {secrets_file}"
        )

    try:
        with secrets_file.open("r", encoding="utf-8") as file:
            environment = json.load(file)

    except json.JSONDecodeError as exc:
        raise ValueError(
            f"El archivo JSON tiene un formato inválido: {secrets_file}"
        ) from exc

    if not isinstance(environment, dict):
        raise ValueError(
            "El archivo de configuración debe contener un objeto JSON."
        )

    required_keys = {
        "SECRET_KEY",
        "DB_ENGINE",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
        "DB_HOST",
        "DB_PORT",
    }

    missing_keys = required_keys.difference(environment)

    if missing_keys:
        raise ValueError(
            "Faltan variables obligatorias en la configuración: "
            + ", ".join(sorted(missing_keys))
        )

    return environment
