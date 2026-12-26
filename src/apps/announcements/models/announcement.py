from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q


class Announcement(models.Model):
    title = models.CharField(
        max_length=180,
        verbose_name="Título",
    )

    content = models.TextField(
        verbose_name="Contenido",
    )

    is_published = models.BooleanField(
        default=False,
        db_index=True,
        verbose_name="Publicado",
    )

    starts_at = models.DateTimeField(
        verbose_name="Fecha de inicio",
    )

    ends_at = models.DateTimeField(
        verbose_name="Fecha de finalización",
    )

    display_order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name="Orden de presentación",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de creación",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Última modificación",
    )

    class Meta:
        verbose_name = "Aviso"
        verbose_name_plural = "Avisos"
        ordering = ["display_order", "-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=Q(starts_at__lt=F("ends_at")),
                name="announcement_valid_date_range",
            ),
        ]

        indexes = [
            models.Index(
                fields=["is_published", "starts_at", "ends_at"],
                name="announcement_availability_idx",
            ),
        ]

    def clean(self):
        super().clean()

        if self.starts_at and self.ends_at:
            if self.starts_at >= self.ends_at:
                raise ValidationError({
                    "ends_at": (
                        "La fecha de finalización debe ser "
                        "posterior a la fecha de inicio."
                    )
                })

    def __str__(self) -> str:
        return self.title