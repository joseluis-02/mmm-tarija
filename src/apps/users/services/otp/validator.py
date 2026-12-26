from __future__ import annotations

from django.conf import settings

from apps.users.services.otp.storage import (
    OTP_VALID,
    validate_and_consume_otp,
)


def validate_otp(
    email: str,
    code: str,
) -> bool:
    """
    Valida un OTP y lo consume cuando es correcto.

    Devuelve True únicamente cuando el código es válido
    y ha sido consumido correctamente.
    """

    if not isinstance(email, str) or not isinstance(code, str):
        return False

    normalized_email = email.strip().casefold()
    normalized_code = code.strip()

    if not normalized_email:
        return False

    if (
        len(normalized_code) != settings.OTP_LENGTH
        or not normalized_code.isascii()
        or not normalized_code.isdigit()
    ):
        return False

    result = validate_and_consume_otp(
        email=normalized_email,
        code=normalized_code,
    )

    return result == OTP_VALID