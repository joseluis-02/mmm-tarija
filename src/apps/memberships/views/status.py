from __future__ import annotations

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.memberships.selectors import get_latest_membership


@login_required
def membership_status(request):
    """
    Muestra el estado de la solicitud o membresía del usuario.
    """

    membership = get_latest_membership(
        request.user.pk,
    )

    return render(
        request,
        "memberships/status.html",
        {
            "membership": membership,
        },
    )