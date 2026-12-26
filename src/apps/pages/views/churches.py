from __future__ import annotations

from django.shortcuts import render

from apps.churches.selectors import get_active_church_structure


def church_list(request):
    """
    Muestra la estructura institucional de iglesias de MMM Tarija.
    """

    churches = get_active_church_structure()

    return render(
        request,
        "pages/churches/list.html",
        {
            "churches": churches,
        },
    )