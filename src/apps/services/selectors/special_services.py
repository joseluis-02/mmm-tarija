from django.db.models import QuerySet
from django.utils import timezone

from apps.services.models import SpecialService


def get_active_special_services() -> QuerySet[SpecialService]:
    """
    Obtiene los servicios especiales cuya fecha de realización
    todavía no ha llegado.
    """
    return SpecialService.objects.filter(
        starts_at__gte=timezone.now(),
    ).order_by("starts_at")