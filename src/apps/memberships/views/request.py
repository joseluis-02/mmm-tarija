from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import redirect, render

from apps.memberships.forms import MembershipRequestForm
from apps.memberships.selectors import get_current_membership
from apps.memberships.services import MembershipService


@login_required
def membership_request(request):
    """
    Permite solicitar pertenencia a una iglesia.
    """

    membership = get_current_membership(
        request.user.pk,
    )

    if membership:
        return render(
            request,
            "memberships/request.html",
            {
                "membership": membership,
                "form": None,
            },
        )

    if request.method == "POST":
        form = MembershipRequestForm(
            request.POST,
            user=request.user,
        )

        if form.is_valid():
            try:
                MembershipService.request(
                    user_id=request.user.pk,
                    church_id=form.cleaned_data["church"].pk,
                )

                messages.success(
                    request,
                    "Tu solicitud de pertenencia fue enviada "
                    "correctamente. Está pendiente de aprobación.",
                )

                return redirect("memberships:request")

            except ValidationError as exc:
                form.add_error(None, exc)

            except IntegrityError:
                form.add_error(
                    None,
                    "Ya tienes una solicitud o membresía vigente.",
                )

    else:
        form = MembershipRequestForm(
            user=request.user,
        )

    return render(
        request,
        "memberships/request.html",
        {
            "membership": None,
            "form": form,
        },
    )