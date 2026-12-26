from __future__ import annotations

from django.db.models import QuerySet
from django.utils import timezone

from apps.announcements.models import Announcement


def get_active_announcements() -> QuerySet[Announcement]:
    """
    Obtiene los avisos publicados que se encuentran dentro
    de su período de disponibilidad.
    """
    now = timezone.now()

    return Announcement.objects.filter(
        is_published=True,
        starts_at__lte=now,
        ends_at__gt=now,
    ).only(
        "id",
        "title",
        "content",
        "starts_at",
        "ends_at",
        "display_order",
    )


def get_announcement_by_id(
    announcement_id: int,
) -> Announcement | None:
    """
    Obtiene un aviso publicado por su identificador.
    """
    now = timezone.now()

    return Announcement.objects.filter(
        pk=announcement_id,
        is_published=True,
        starts_at__lte=now,
        ends_at__gt=now,
    ).first()