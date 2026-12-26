from django.db import models
from django.db.models import Q


class SpecialService(models.Model):

    title = models.CharField(
        max_length=150,
        verbose_name="Título",
    )

    description = models.TextField(
        blank=True,
        verbose_name="Descripción",
    )

    starts_at = models.DateTimeField(
        verbose_name="Fecha y hora del servicio",
    )

    location = models.CharField(
        max_length=100,
        default="Iglesia Central Tarija",
        verbose_name="Lugar",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de publicación",
    )

    class Meta:
        db_table = "services_special_service"
        ordering = ("starts_at",)
        verbose_name = "Servicio especial"
        verbose_name_plural = "Servicios especiales"

        indexes = [
            models.Index(
                fields=("starts_at",),
                name="special_service_start_idx",
            ),
            models.Index(
                fields=("created_at",),
                name="special_service_created_idx",
            ),
        ]

        constraints = [
            models.CheckConstraint(
                condition=Q(starts_at__gt=models.F("created_at")),
                name="special_service_future_start",
            ),
        ]

    def __str__(self) -> str:
        return self.title