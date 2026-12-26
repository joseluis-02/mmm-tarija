from __future__ import annotations

import hmac

from django.conf import settings
from django.utils.crypto import salted_hmac


def generate_otp_digest(
    email: str,
    code: str,
) -> str:
    """Genera el HMAC del código OTP asociado al correo."""

    normalized_email = email.strip().casefold()
    value = f"{normalized_email}:{code}"

    return salted_hmac(
        key_salt="apps.users.otp",
        value=value,
        secret=settings.SECRET_KEY,
        algorithm="sha256",
    ).hexdigest()


def verify_otp_digest(
    email: str,
    code: str,
    expected_digest: str,
) -> bool:
    """Verifica el código OTP mediante comparación segura."""

    actual_digest = generate_otp_digest(
        email=email,
        code=code,
    )

    return hmac.compare_digest(
        actual_digest,
        expected_digest,
    )


def generate_email_cache_key(email: str) -> str:
    """Genera una clave Redis sin exponer el correo."""

    normalized_email = email.strip().casefold()

    return salted_hmac(
        key_salt="apps.users.otp.cache",
        value=normalized_email,
        secret=settings.SECRET_KEY,
        algorithm="sha256",
    ).hexdigest()


def generate_ip_cache_key(ip_address: str) -> str:
    """Genera una clave Redis sin exponer la dirección IP."""

    return salted_hmac(
        key_salt="apps.users.otp.ip",
        value=ip_address,
        secret=settings.SECRET_KEY,
        algorithm="sha256",
    ).hexdigest()