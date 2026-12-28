from __future__ import annotations

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from apps.announcements.selectors import get_announcement_by_id
from apps.memberships.selectors import user_has_active_membership


#@login_required
def announcement_detail(request, announcement_id: int):
    """
    Muestra el detalle de un aviso a miembros oficiales activos.
    """
    '''
    user = request.user

    if (
        not user.is_email_verified
        or not user_has_active_membership(user.pk)
    ):
        raise PermissionDenied(
            "Necesitas una membresía oficial activa para consultar "
            "los avisos institucionales."
        )
    '''
    announcement = get_announcement_by_id(announcement_id)

    if announcement is None:
        from django.http import Http404

        raise Http404("El aviso solicitado no está disponible.")

    return render(
        request,
        "announcements/detail.html",
        {
            "announcement": announcement,
        },
    )