from __future__ import annotations

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.users.models.user import User


@transaction.atomic
def get_or_create_verified_user(email: str) -> User | None:
    """
    Obtiene un usuario existente o crea uno nuevo con el correo verificado.

    El usuario solamente se crea después de validar correctamente el OTP.

    Returns:
        User: usuario activo y con correo verificado.
        None: cuando el usuario existente está inactivo.
    """
    if not isinstance(email, str):
        raise ValueError("El correo electrónico no es válido.")

    normalized_email = email.strip().casefold()

    if not normalized_email:
        raise ValueError("El correo electrónico es obligatorio.")

    try:
        user = User.objects.select_for_update().get(
            email=normalized_email,
        )

    except User.DoesNotExist:
        try:
            # El savepoint permite manejar una creación concurrente.
            with transaction.atomic():
                user = User.objects.create_user(
                    email=normalized_email,
                    email_verified_at=timezone.now(),
                    is_active=True,
                )

        except IntegrityError:
            # Otra solicitud pudo haber creado el mismo usuario.
            user = User.objects.select_for_update().get(
                email=normalized_email,
            )

    if not user.is_active:
        return None

    if user.email_verified_at is None:
        user.email_verified_at = timezone.now()
        user.save(update_fields=["email_verified_at"])

    return user
