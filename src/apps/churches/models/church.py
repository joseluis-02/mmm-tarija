from __future__ import annotations

from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class Church(models.Model):
    """
    Representa una iglesia dentro de la estructura institucional
    del Movimiento Misionero Mundial Tarija.

    Permite construir una jerarquía recursiva de iglesias,
    congregaciones y anexos.
    """

    class ChurchType(models.TextChoices):
        CENTRAL = "CENTRAL", "Iglesia central"
        CONGREGATION = "CONGREGATION", "Congregación"
        ANNEX = "ANNEX", "Anexo"

    id = models.UUIDField(
        primary_key=True,
        default=uuid4,
        editable=False,
    )

    name = models.CharField(
        max_length=150,
        verbose_name="Nombre",
    )

    address = models.CharField(
        max_length=255,
        verbose_name="Dirección",
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="children",
        verbose_name="Iglesia superior",
    )

    church_type = models.CharField(
        max_length=20,
        choices=ChurchType.choices,
        default=ChurchType.CONGREGATION,
        verbose_name="Tipo de iglesia",
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Activa",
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
        verbose_name = "Iglesia"
        verbose_name_plural = "Iglesias"
        ordering = ["name"]
        indexes = [
            models.Index(
                fields=["parent", "is_active"],
                name="church_parent_active_idx",
            ),
            models.Index(
                fields=["church_type", "is_active"],
                name="church_type_active_idx",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=~Q(id=models.F("parent")),
                name="church_cannot_be_own_parent",
            ),
        ]

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        """
        Valida las reglas de integridad de la jerarquía institucional.
        """

        super().clean()

        if self.church_type == self.ChurchType.CENTRAL:
            if self.parent_id:
                raise ValidationError({
                    "parent": (
                        "La iglesia central no puede depender "
                        "de otra iglesia."
                    )
                })

        elif self.church_type == self.ChurchType.CONGREGATION:
            if not self.parent_id:
                raise ValidationError({
                    "parent": (
                        "Una congregación debe pertenecer "
                        "a una iglesia central."
                    )
                })

            if self.parent.church_type != self.ChurchType.CENTRAL:
                raise ValidationError({
                    "parent": (
                        "Una congregación debe depender "
                        "de una iglesia central."
                    )
                })

        elif self.church_type == self.ChurchType.ANNEX:
            if not self.parent_id:
                raise ValidationError({
                    "parent": (
                        "Un anexo debe pertenecer "
                        "a una congregación."
                    )
                })

            if self.parent.church_type != self.ChurchType.CONGREGATION:
                raise ValidationError({
                    "parent": (
                        "Un anexo debe depender "
                        "de una congregación."
                    )
                })

        if not self.parent_id:
            return

        ancestor = self.parent
        visited_ids = {self.pk} if self.pk else set()

        while ancestor is not None:
            if ancestor.pk in visited_ids:
                raise ValidationError({
                    "parent": (
                        "La jerarquía de iglesias no puede "
                        "contener ciclos."
                    )
                })

            visited_ids.add(ancestor.pk)
            ancestor = ancestor.parent