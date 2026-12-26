from __future__ import annotations

from django.contrib import admin

from apps.churches.models import Church


@admin.register(Church)
class ChurchAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "church_type",
        "parent",
        "is_active",
        "created_at",
    )

    list_filter = (
        "church_type",
        "is_active",
        "created_at",
    )

    search_fields = (
        "name",
        "address",
    )

    raw_id_fields = (
        "parent",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Información de la iglesia",
            {
                "fields": (
                    "id",
                    "name",
                    "church_type",
                    "address",
                    "parent",
                ),
            },
        ),
        (
            "Estado",
            {
                "fields": (
                    "is_active",
                ),
            },
        ),
        (
            "Información del sistema",
            {
                "classes": ("collapse",),
                "fields": (
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )

    ordering = (
        "name",
    )

    list_select_related = (
        "parent",
    )

    list_per_page = 25