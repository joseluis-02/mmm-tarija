from __future__ import annotations

from uuid import uuid4

from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.memberships.choices import MembershipStatus


class Membership(models.Model):
    """
    Representa la relación institucional entre un usuario
    y una iglesia del Movimiento Misionero Mundial Tarija.

    Conserva el historial de solicitudes y pertenencias.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid4,
        editable=False,
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="memberships",
        verbose_name="Usuario",
    )

    church = models.ForeignKey(
        "churches.Church",
        on_delete=models.PROTECT,
        related_name="memberships",
        verbose_name="Iglesia",
    )

    status = models.CharField(
        max_length=15,
        choices=MembershipStatus.choices,
        default=MembershipStatus.PENDING,
        verbose_name="Estado",
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_memberships",
        verbose_name="Revisado por",
    )

    requested_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de solicitud",
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Fecha de revisión",
    )

    ended_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Fecha de finalización",
    )

    rejection_reason = models.TextField(
        blank=True,
        verbose_name="Motivo del rechazo",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de creación",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Última actualización",
    )

    class Meta:
        verbose_name = "Membresía"
        verbose_name_plural = "Membresías"
        ordering = ["-requested_at"]

        indexes = [
            models.Index(
                fields=["church", "status"],
                name="membership_church_status_idx",
            ),
            models.Index(
                fields=["user", "status"],
                name="membership_user_status_idx",
            ),
        ]

        constraints = [
            models.UniqueConstraint(
                fields=["user"],
                condition=Q(
                    status__in=[
                        MembershipStatus.PENDING,
                        MembershipStatus.ACTIVE,
                        MembershipStatus.SUSPENDED,
                    ]
                ),
                name="unique_current_user_membership",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.user} - {self.church} ({self.get_status_display()})"