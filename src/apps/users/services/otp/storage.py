from __future__ import annotations

from functools import lru_cache
from uuid import uuid4

from django.conf import settings

from redis import Redis

from apps.users.services.otp.security import (
    generate_email_cache_key,
    generate_otp_digest,
    verify_otp_digest,
)


OTP_KEY_PREFIX = "mmm_tarija:otp"

OTP_VALID = 1
OTP_INVALID = 0
OTP_EXHAUSTED = 2
OTP_RESERVATION_LOST = 3

OTP_LOCK_TIMEOUT_SECONDS = 15


@lru_cache(maxsize=1)
def _get_redis_client() -> Redis:
    """Obtiene el cliente Redis para las operaciones OTP."""

    return Redis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
    )


def _get_otp_keys(email: str) -> tuple[str, str, str, str]:
    """Construye las claves Redis del OTP."""

    email_hash = generate_email_cache_key(email)
    base_key = f"{OTP_KEY_PREFIX}:{email_hash}"

    return (
        f"{base_key}:digest",
        f"{base_key}:attempts",
        f"{base_key}:lock",
        f"{base_key}:generation",
    )


def store_otp(
    email: str,
    code: str,
    request_id: str,
) -> bool:
    """
    Almacena el HMAC del OTP si la solicitud sigue siendo propietaria
    del intervalo de reenvío.

    Devuelve False si la reserva expiró o pertenece a otra solicitud.
    """

    normalized_email = email.strip().casefold()

    digest = generate_otp_digest(
        email=normalized_email,
        code=code,
    )

    digest_key, attempts_key, lock_key, generation_key = (
        _get_otp_keys(normalized_email)
    )

    email_hash = generate_email_cache_key(normalized_email)
    resend_key = f"{OTP_KEY_PREFIX}:resend:{email_hash}"

    expiration = settings.OTP_EXPIRATION_SECONDS

    script = """
        local current_request = redis.call("GET", KEYS[1])

        if current_request ~= ARGV[1] then
            return 0
        end

        redis.call("DEL", KEYS[4])

        redis.call(
            "SET",
            KEYS[2],
            ARGV[2],
            "EX",
            ARGV[3]
        )

        redis.call(
            "SET",
            KEYS[3],
            "0",
            "EX",
            ARGV[3]
        )

        redis.call(
            "SET",
            KEYS[5],
            ARGV[1],
            "EX",
            ARGV[3]
        )

        return 1
    """

    result = _get_redis_client().eval(
        script,
        5,
        resend_key,
        digest_key,
        attempts_key,
        lock_key,
        generation_key,
        request_id,
        digest,
        expiration,
    )

    return int(result) == 1


def reserve_otp_validation(
    email: str,
) -> tuple[str, str] | None:
    """Reserva temporalmente un OTP para su validación."""

    normalized_email = email.strip().casefold()

    digest_key, _, lock_key, _ = _get_otp_keys(
        normalized_email
    )

    token = uuid4().hex

    script = """
        local digest = redis.call("GET", KEYS[1])

        if not digest then
            return false
        end

        local acquired = redis.call(
            "SET",
            KEYS[2],
            ARGV[1],
            "NX",
            "EX",
            ARGV[2]
        )

        if not acquired then
            return false
        end

        return digest
    """

    digest = _get_redis_client().eval(
        script,
        2,
        digest_key,
        lock_key,
        token,
        OTP_LOCK_TIMEOUT_SECONDS,
    )

    if digest is None:
        return None

    return token, digest


def finalize_otp_validation(
    email: str,
    token: str,
    is_valid: bool,
) -> int:
    """Finaliza atómicamente la validación de un OTP."""

    normalized_email = email.strip().casefold()

    digest_key, attempts_key, lock_key, generation_key = (
        _get_otp_keys(normalized_email)
    )

    script = """
        local current_token = redis.call("GET", KEYS[3])

        if current_token ~= ARGV[1] then
            return 3
        end

        local digest = redis.call("GET", KEYS[1])

        if not digest then
            redis.call("DEL", KEYS[3])
            return 0
        end

        if ARGV[2] == "1" then
            redis.call(
                "DEL",
                KEYS[1],
                KEYS[2],
                KEYS[3],
                KEYS[4]
            )

            return 1
        end

        local attempts = redis.call("INCR", KEYS[2])

        if attempts == 1 then
            local remaining_ttl = redis.call("TTL", KEYS[1])

            if remaining_ttl > 0 then
                redis.call("EXPIRE", KEYS[2], remaining_ttl)
            end
        end

        if attempts >= tonumber(ARGV[3]) then
            redis.call(
                "DEL",
                KEYS[1],
                KEYS[2],
                KEYS[3],
                KEYS[4]
            )

            return 2
        end

        redis.call("DEL", KEYS[3])

        return 0
    """

    result = _get_redis_client().eval(
        script,
        4,
        digest_key,
        attempts_key,
        lock_key,
        generation_key,
        token,
        "1" if is_valid else "0",
        settings.OTP_MAX_ATTEMPTS,
    )

    return int(result)


def validate_and_consume_otp(
    email: str,
    code: str,
) -> int:
    """Reserva, compara y consume un OTP."""

    normalized_email = email.strip().casefold()

    reservation = reserve_otp_validation(
        normalized_email,
    )

    if reservation is None:
        return OTP_INVALID

    token, expected_digest = reservation

    try:
        is_valid = verify_otp_digest(
            email=normalized_email,
            code=code,
            expected_digest=expected_digest,
        )

    except Exception:
        _release_validation_lock(
            email=normalized_email,
            token=token,
        )
        raise

    return finalize_otp_validation(
        email=normalized_email,
        token=token,
        is_valid=is_valid,
    )


def _release_validation_lock(
    email: str,
    token: str,
) -> None:
    """Libera una reserva de validación si pertenece a la solicitud."""

    _, _, lock_key, _ = _get_otp_keys(email)

    script = """
        if redis.call("GET", KEYS[1]) == ARGV[1] then
            return redis.call("DEL", KEYS[1])
        end

        return 0
    """

    _get_redis_client().eval(
        script,
        1,
        lock_key,
        token,
    )


def delete_otp(
    email: str,
    request_id: str,
) -> bool:
    """Elimina el OTP únicamente si pertenece a la solicitud."""

    normalized_email = email.strip().casefold()

    digest_key, attempts_key, lock_key, generation_key = (
        _get_otp_keys(normalized_email)
    )

    script = """
        local generation = redis.call("GET", KEYS[4])

        if generation ~= ARGV[1] then
            return 0
        end

        redis.call(
            "DEL",
            KEYS[1],
            KEYS[2],
            KEYS[3],
            KEYS[4]
        )

        return 1
    """

    result = _get_redis_client().eval(
        script,
        4,
        digest_key,
        attempts_key,
        lock_key,
        generation_key,
        request_id,
    )

    return int(result) == 1


def reserve_otp_request(
    email_hash: str,
    ip_hash: str,
    email_limit: int,
    email_window: int,
    ip_limit: int,
    ip_window: int,
    resend_interval: int,
) -> str | None:
    """
    Reserva una solicitud OTP y comprueba sus límites atómicamente.

    Devuelve el identificador de solicitud cuando es permitida.
    Devuelve None cuando se supera algún límite.
    """

    request_id = uuid4().hex

    email_rate_key = f"{OTP_KEY_PREFIX}:rate:email:{email_hash}"
    ip_rate_key = f"{OTP_KEY_PREFIX}:rate:ip:{ip_hash}"
    resend_key = f"{OTP_KEY_PREFIX}:resend:{email_hash}"

    script = """
        local email_count = tonumber(
            redis.call("GET", KEYS[1]) or "0"
        )

        local ip_count = tonumber(
            redis.call("GET", KEYS[2]) or "0"
        )

        if redis.call("EXISTS", KEYS[3]) == 1 then
            return 0
        end

        if email_count >= tonumber(ARGV[1]) then
            return 0
        end

        if ip_count >= tonumber(ARGV[3]) then
            return 0
        end

        if email_count == 0 then
            redis.call(
                "SET",
                KEYS[1],
                1,
                "EX",
                ARGV[2]
            )
        else
            redis.call("INCR", KEYS[1])
        end

        if ip_count == 0 then
            redis.call(
                "SET",
                KEYS[2],
                1,
                "EX",
                ARGV[4]
            )
        else
            redis.call("INCR", KEYS[2])
        end

        redis.call(
            "SET",
            KEYS[3],
            ARGV[6],
            "EX",
            ARGV[5]
        )

        return 1
    """

    result = _get_redis_client().eval(
        script,
        3,
        email_rate_key,
        ip_rate_key,
        resend_key,
        email_limit,
        email_window,
        ip_limit,
        ip_window,
        resend_interval,
        request_id,
    )

    return request_id if int(result) == 1 else None


def release_otp_request(
    email_hash: str,
    request_id: str,
) -> bool:
    """Libera el intervalo de reenvío si pertenece a la solicitud."""

    resend_key = f"{OTP_KEY_PREFIX}:resend:{email_hash}"

    script = """
        if redis.call("GET", KEYS[1]) == ARGV[1] then
            return redis.call("DEL", KEYS[1])
        end

        return 0
    """

    result = _get_redis_client().eval(
        script,
        1,
        resend_key,
        request_id,
    )

    return int(result) == 1
