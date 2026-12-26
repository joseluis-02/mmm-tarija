from __future__ import annotations

from uuid import UUID

from django.db.models import Prefetch, QuerySet

from apps.churches.models import Church


def get_church_by_id(church_id: UUID) -> Church:
    """
    Obtiene una iglesia por su identificador.
    """

    return Church.objects.select_related(
        "parent",
    ).get(
        pk=church_id,
    )


def get_churches(
    *,
    is_active: bool | None = None,
    church_type: str | None = None,
    parent_id: UUID | None = None,
) -> QuerySet[Church]:
    """
    Obtiene iglesias aplicando filtros opcionales.
    """

    queryset = Church.objects.select_related(
        "parent",
    )

    if is_active is not None:
        queryset = queryset.filter(
            is_active=is_active,
        )

    if church_type is not None:
        queryset = queryset.filter(
            church_type=church_type,
        )

    if parent_id is not None:
        queryset = queryset.filter(
            parent_id=parent_id,
        )

    return queryset.order_by("name")


def get_active_churches() -> QuerySet[Church]:
    """
    Obtiene todas las iglesias activas.
    """

    return get_churches(
        is_active=True,
    )


def get_root_churches(
    *,
    is_active: bool | None = None,
) -> QuerySet[Church]:
    """
    Obtiene las iglesias que no tienen una iglesia superior.
    """

    queryset = Church.objects.filter(
        parent__isnull=True,
    )

    if is_active is not None:
        queryset = queryset.filter(
            is_active=is_active,
        )

    return queryset.order_by("name")


def get_church_children(
    church_id: UUID,
    *,
    is_active: bool | None = None,
) -> QuerySet[Church]:
    """
    Obtiene las iglesias que dependen directamente de otra.
    """

    queryset = Church.objects.filter(
        parent_id=church_id,
    )

    if is_active is not None:
        queryset = queryset.filter(
            is_active=is_active,
        )

    return queryset.order_by("name")


def get_active_church_structure() -> QuerySet[Church]:
    """
    Obtiene la estructura jerárquica de iglesias activas.

    Incluye la iglesia central, sus congregaciones
    y los anexos correspondientes a cada congregación.
    """

    active_annexes = (
        Church.objects.filter(
            is_active=True,
            church_type=Church.ChurchType.ANNEX,
        )
        .order_by("name")
    )

    active_congregations = (
        Church.objects.filter(
            is_active=True,
            church_type=Church.ChurchType.CONGREGATION,
        )
        .order_by("name")
        .prefetch_related(
            Prefetch(
                "children",
                queryset=active_annexes,
                to_attr="active_children",
            )
        )
    )

    return (
        Church.objects.filter(
            is_active=True,
            church_type=Church.ChurchType.CENTRAL,
            parent__isnull=True,
        )
        .order_by("name")
        .prefetch_related(
            Prefetch(
                "children",
                queryset=active_congregations,
                to_attr="active_children",
            )
        )
    )