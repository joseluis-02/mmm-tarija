from __future__ import annotations

from uuid import UUID

from django.db.models import QuerySet

from apps.memberships.choices import MembershipStatus
from apps.memberships.models import Membership


CURRENT_MEMBERSHIP_STATUSES = (
    MembershipStatus.PENDING,
    MembershipStatus.ACTIVE,
    MembershipStatus.SUSPENDED,
)


def get_membership_by_id(
    membership_id: UUID,
) -> Membership:
    """
    Obtiene una membresía por su identificador.
    """

    return Membership.objects.select_related(
        "user",
        "church",
        "reviewed_by",
    ).get(pk=membership_id)


def get_memberships(
    *,
    user_id: UUID | None = None,
    church_id: UUID | None = None,
    status: str | None = None,
) -> QuerySet[Membership]:
    """
    Obtiene membresías aplicando filtros opcionales.
    """

    queryset = Membership.objects.select_related(
        "user",
        "church",
        "reviewed_by",
    )

    if user_id is not None:
        queryset = queryset.filter(user_id=user_id)

    if church_id is not None:
        queryset = queryset.filter(church_id=church_id)

    if status is not None:
        queryset = queryset.filter(status=status)

    return queryset


def get_current_membership(
    user_id: UUID,
) -> Membership | None:
    """
    Obtiene la relación institucional vigente de un usuario.
    """

    return get_memberships(
        user_id=user_id,
    ).filter(
        status__in=CURRENT_MEMBERSHIP_STATUSES,
    ).first()


def get_pending_memberships(
    *,
    church_id: UUID | None = None,
) -> QuerySet[Membership]:
    """
    Obtiene las solicitudes pendientes de aprobación.
    """

    queryset = get_memberships(
        status=MembershipStatus.PENDING,
    )

    if church_id is not None:
        queryset = queryset.filter(church_id=church_id)

    return queryset


def get_active_memberships(
    *,
    church_id: UUID | None = None,
) -> QuerySet[Membership]:
    """
    Obtiene las membresías oficiales activas.
    """

    queryset = get_memberships(
        status=MembershipStatus.ACTIVE,
    )

    if church_id is not None:
        queryset = queryset.filter(church_id=church_id)

    return queryset


def get_church_members(
    church_id: UUID,
) -> QuerySet[Membership]:
    """
    Obtiene los miembros oficiales de una iglesia.
    """

    return get_active_memberships(
        church_id=church_id,
    )


def get_user_membership_history(
    user_id: UUID,
) -> QuerySet[Membership]:
    """
    Obtiene el historial completo de membresías de un usuario.
    """

    return get_memberships(
        user_id=user_id,
    )

def get_latest_membership(
    user_id: UUID,
) -> Membership | None:
    """
    Obtiene la solicitud o membresía más reciente de un usuario.
    """

    return get_memberships(
        user_id=user_id,
    ).first()


def user_has_active_membership(
    user_id: UUID,
) -> bool:
    """
    Comprueba si un usuario tiene una membresía oficial activa.
    """
    return Membership.objects.filter(
        user_id=user_id,
        status=MembershipStatus.ACTIVE,
    ).exists()