from dataclasses import dataclass
from datetime import datetime

from django.utils import timezone

from apps.services.models import SpecialService
from apps.services.selectors.special_services import (
    get_active_special_services,
)
from apps.services.services.weekly_schedule import (
    ScheduledWeeklyService,
    get_next_weekly_service,
)


@dataclass(frozen=True, slots=True)
class UpcomingService:
    service_type: str
    title: str
    description: str
    location: str
    starts_at: datetime
    ends_at: datetime | None
    special_service: SpecialService | None = None
    weekly_service: ScheduledWeeklyService | None = None


def get_upcoming_service() -> UpcomingService:
    """
    Obtiene el próximo servicio dando prioridad absoluta
    a los servicios especiales publicados.
    """
    special_service = get_active_special_services().first()

    if special_service:
        return UpcomingService(
            service_type="SPECIAL",
            title=special_service.title,
            description=special_service.description,
            location=special_service.location,
            starts_at=special_service.starts_at,
            ends_at=None,
            special_service=special_service,
        )

    weekly_service = get_next_weekly_service()

    return UpcomingService(
        service_type="WEEKLY",
        title=weekly_service.service.title,
        description=weekly_service.service.description,
        location=weekly_service.service.location,
        starts_at=weekly_service.starts_at,
        ends_at=weekly_service.ends_at,
        weekly_service=weekly_service,
    )