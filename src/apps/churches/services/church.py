from __future__ import annotations

from typing import Any
from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.churches.models import Church


class ChurchService:
    """
    Gestiona las operaciones de negocio relacionadas con iglesias.
    """

    @staticmethod
    @transaction.atomic
    def create(
        *,
        name: str,
        address: str,
        church_type: str,
        parent: Church | None = None,
        is_active: bool = True,
    ) -> Church:
        """
        Crea una iglesia y valida su información.
        """

        if parent is not None:
            parent = Church.objects.select_for_update().get(
                pk=parent.pk,
            )

        church = Church(
            name=name,
            address=address,
            church_type=church_type,
            parent=parent,
            is_active=is_active,
        )

        church.full_clean()
        church.save()

        return church

    @staticmethod
    @transaction.atomic
    def update(
        church_id: UUID,
        **changes: Any,
    ) -> Church:
        """
        Actualiza la información de una iglesia.
        """

        allowed_fields = {
            "name",
            "address",
            "church_type",
            "is_active",
        }

        invalid_fields = set(changes) - allowed_fields

        if invalid_fields:
            raise ValidationError({
                "fields": (
                    f"Campos no permitidos: "
                    f"{', '.join(sorted(invalid_fields))}"
                )
            })

        church = Church.objects.select_for_update().get(
            pk=church_id,
        )

        for field, value in changes.items():
            setattr(church, field, value)

        church.full_clean()
        church.save()

        return church

    @staticmethod
    @transaction.atomic
    def change_parent(
        church_id: UUID,
        parent_id: UUID | None,
    ) -> Church:
        """
        Cambia la iglesia superior de una iglesia.

        Impide que una iglesia dependa de sí misma
        o de cualquiera de sus descendientes.
        """

        church = Church.objects.select_for_update().get(
            pk=church_id,
        )

        parent = None

        if parent_id is not None:
            parent = Church.objects.select_for_update().get(
                pk=parent_id,
            )

        ancestor = parent

        while ancestor is not None:
            if ancestor.pk == church.pk:
                raise ValidationError({
                    "parent": (
                        "No se puede establecer una dependencia "
                        "circular en la jerarquía de iglesias."
                    )
                })

            ancestor = ancestor.parent

        church.parent = parent

        church.full_clean()
        church.save(update_fields=["parent", "updated_at"])

        return church

    @staticmethod
    @transaction.atomic
    def set_active(
        church_id: UUID,
        is_active: bool,
    ) -> Church:
        """
        Activa o desactiva una iglesia.
        """

        church = Church.objects.select_for_update().get(
            pk=church_id,
        )

        church.is_active = is_active

        church.full_clean()
        church.save(update_fields=["is_active", "updated_at"])

        return church