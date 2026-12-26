from __future__ import annotations

import secrets

from django.conf import settings


def generate_otp() -> str:
    """Genera un código OTP numérico de longitud configurable."""

    length = settings.OTP_LENGTH

    if length < 6:
        raise ValueError(
            "La longitud del código OTP debe ser de al menos 6 dígitos."
        )

    code = secrets.randbelow(10**length)

    return f"{code:0{length}d}"