from __future__ import annotations

import logging

from django.conf import settings
from django.core.validators import validate_email

from apps.users.services.otp.generator import generate_otp
from apps.users.services.otp.security import (
    generate_email_cache_key,
    generate_ip_cache_key,
)
from apps.users.services.otp.sender import send_otp_email
from apps.users.services.otp.storage import (
    delete_otp,
    release_otp_request,
    reserve_otp_request,
    store_otp,
)
from apps.users.services.otp.validator import validate_otp as validate_code


logger = logging.getLogger(__name__)


def _normalize_email(email: str) -> str:
    """
    Normaliza y valida una dirección de correo electrónico.
    """
    if not isinstance(email, str):
        raise ValueError("El correo electrónico no es válido.")

    normalized_email = email.strip().casefold()

    validate_email(normalized_email)

    return normalized_email


def request_otp(email: str, ip_address: str) -> bool:
    """
    Genera y envía un código OTP.

    Aplica límites de solicitudes por correo electrónico y dirección IP.
    Cada solicitud utiliza un identificador único para evitar que
    operaciones concurrentes afecten códigos más recientes.
    """
    normalized_email = _normalize_email(email)

    if not isinstance(ip_address, str) or not ip_address.strip():
        return False

    email_hash = generate_email_cache_key(normalized_email)
    ip_hash = generate_ip_cache_key(ip_address.strip())

    try:
        request_id = reserve_otp_request(
            email_hash=email_hash,
            ip_hash=ip_hash,
            email_limit=settings.OTP_EMAIL_RATE_LIMIT,
            email_window=settings.OTP_EMAIL_RATE_WINDOW_SECONDS,
            ip_limit=settings.OTP_IP_RATE_LIMIT,
            ip_window=settings.OTP_IP_RATE_WINDOW_SECONDS,
            resend_interval=settings.OTP_RESEND_INTERVAL_SECONDS,
        )
    except Exception:
        logger.exception(
            "Error al reservar una solicitud OTP para %s.",
            normalized_email,
        )
        return False

    if not request_id:
        return False

    try:
        code = generate_otp()

        stored = store_otp(
            email=normalized_email,
            code=code,
            request_id=request_id,
        )

        if not stored:
            raise RuntimeError(
                "No se pudo almacenar el código OTP de la solicitud."
            )

        sent = send_otp_email(
            email=normalized_email,
            code=code,
        )

        if not sent:
            raise RuntimeError(
                "No se pudo enviar el correo electrónico con el código OTP."
            )

        return True

    except Exception:
        logger.exception(
            "Error al procesar la solicitud OTP para %s.",
            normalized_email,
        )

        try:
            delete_otp(
                email=normalized_email,
                request_id=request_id,
            )
        except Exception:
            logger.exception(
                "Error al eliminar el OTP de la solicitud %s.",
                request_id,
            )

        try:
            release_otp_request(
                email_hash=email_hash,
                request_id=request_id,
            )
        except Exception:
            logger.exception(
                "Error al liberar la reserva de la solicitud %s.",
                request_id,
            )

        return False


def verify_otp(email: str, code: str) -> bool:
    """
    Verifica y consume un código OTP válido.
    """
    normalized_email = _normalize_email(email)

    if not isinstance(code, str):
        return False

    normalized_code = code.strip()

    if (
        len(normalized_code) != settings.OTP_LENGTH
        or not normalized_code.isascii()
        or not normalized_code.isdigit()
    ):
        return False

    return validate_code(
        email=normalized_email,
        code=normalized_code,
    )