from __future__ import annotations

from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):
    """Manager personalizado para el modelo User."""

    use_in_migrations = True

    @staticmethod
    def _normalize_email(email: str) -> str:
        """Normaliza el email antes de persistirlo."""

        return email.strip().casefold()

    def _create_user(
        self,
        email: str,
        **extra_fields,
    ):
        """Crea y persiste un usuario."""

        if not email:
            raise ValueError(
                "El email es obligatorio."
            )

        email = self._normalize_email(email)

        user = self.model(
            email=email,
            **extra_fields,
        )

        # La autenticación se realizará mediante códigos OTP.
        user.set_unusable_password()

        user.save(
            using=self._db,
        )

        return user

    def create_user(
        self,
        email: str,
        password: str | None = None,
        **extra_fields,
    ):
        """Crea un usuario normal."""

        extra_fields.setdefault(
            "is_active",
            True,
        )

        extra_fields.setdefault(
            "is_staff",
            False,
        )

        extra_fields.setdefault(
            "is_superuser",
            False,
        )

        if extra_fields["is_staff"] is not False:
            raise ValueError(
                "Un usuario normal no puede tener is_staff=True."
            )

        if extra_fields["is_superuser"] is not False:
            raise ValueError(
                "Un usuario normal no puede tener is_superuser=True."
            )

        return self._create_user(
            email=email,
            **extra_fields,
        )

    def create_superuser(
        self,
        email: str,
        password: str | None = None,
        **extra_fields,
    ):
        """Crea un superusuario para administración."""

        extra_fields.setdefault(
            "is_active",
            True,
        )

        extra_fields.setdefault(
            "is_staff",
            True,
        )

        extra_fields.setdefault(
            "is_superuser",
            True,
        )

        if extra_fields["is_active"] is not True:
            raise ValueError(
                "El superusuario debe tener is_active=True."
            )

        if extra_fields["is_staff"] is not True:
            raise ValueError(
                "El superusuario debe tener is_staff=True."
            )

        if extra_fields["is_superuser"] is not True:
            raise ValueError(
                "El superusuario debe tener is_superuser=True."
            )

        return self._create_user(
            email=email,
            **extra_fields,
        )