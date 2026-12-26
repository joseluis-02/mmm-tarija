from __future__ import annotations

import uuid

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.users.managers.user import UserManager


class User(
    AbstractBaseUser,
    PermissionsMixin,
):
    """Modelo personalizado de usuarios."""

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="Identificador",
    )

    email = models.EmailField(
        unique=True,
        max_length=254,
        verbose_name="Correo electrónico",
    )

    email_verified_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Correo verificado el",
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Activo",
    )

    is_staff = models.BooleanField(
        default=False,
        verbose_name="Acceso administrativo",
    )

    date_joined = models.DateTimeField(
        default=timezone.now,
        verbose_name="Fecha de registro",
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        db_table = "users_user"
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        ordering = ("-date_joined",)

    def __str__(self) -> str:
        return self.email

    @property
    def is_email_verified(self) -> bool:
        """Indica si el correo electrónico fue verificado."""

        return self.email_verified_at is not None