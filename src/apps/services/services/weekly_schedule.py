from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from django.utils import timezone

from apps.services.choices import WEEKLY_SERVICES, WeeklyService


@dataclass(frozen=True, slots=True)
class ScheduledWeeklyService:
    service: WeeklyService
    starts_at: datetime
    ends_at: datetime


def get_next_weekly_service(
    reference: datetime | None = None,
) -> ScheduledWeeklyService:
    """
    Calcula el siguiente culto semanal considerando la fecha y hora actual.

    Si un culto ya comenzó, se mantiene como próximo hasta su finalización.
    """
    current_datetime = reference or timezone.localtime()
    current_date = current_datetime.date()
    current_time = current_datetime.timetz().replace(tzinfo=None)

    current_weekday = current_date.isoweekday()

    candidates: list[ScheduledWeeklyService] = []

    for service in WEEKLY_SERVICES:
        days_ahead = (service.weekday - current_weekday) % 7

        service_date = current_date + timedelta(days=days_ahead)

        starts_at = timezone.make_aware(
            datetime.combine(service_date, service.start_time),
            timezone.get_current_timezone(),
        )

        ends_at = timezone.make_aware(
            datetime.combine(service_date, service.end_time),
            timezone.get_current_timezone(),
        )

        if ends_at <= current_datetime:
            service_date += timedelta(days=7)

            starts_at = timezone.make_aware(
                datetime.combine(service_date, service.start_time),
                timezone.get_current_timezone(),
            )

            ends_at = timezone.make_aware(
                datetime.combine(service_date, service.end_time),
                timezone.get_current_timezone(),
            )

        candidates.append(
            ScheduledWeeklyService(
                service=service,
                starts_at=starts_at,
                ends_at=ends_at,
            )
        )

    return min(
        candidates,
        key=lambda item: item.starts_at,
    )