from django.shortcuts import render

from apps.services.choices import WEEKLY_SERVICES
from apps.services.selectors import get_upcoming_service
from apps.services.selectors.special_services import (
    get_active_special_services,
)


def home_view(request):
    context = {
        "upcoming_service": get_upcoming_service(),
        "weekly_services": WEEKLY_SERVICES,
        "special_services": get_active_special_services(),
    }

    return render(request, "pages/home.html", context)