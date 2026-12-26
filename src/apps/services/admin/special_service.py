from django.contrib import admin

from apps.services.models import SpecialService


@admin.register(SpecialService)
class SpecialServiceAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "starts_at",
        "location",
        "created_at",
    )

    list_display_links = (
        "title",
    )

    list_filter = (
        "starts_at",
        "created_at",
    )

    search_fields = (
        "title",
        "description",
        "location",
    )

    ordering = (
        "starts_at",
    )

    readonly_fields = (
        "created_at",
    )

    date_hierarchy = "starts_at"

    list_per_page = 25

    fieldsets = (
        (
            "Información del servicio",
            {
                "fields": (
                    "title",
                    "description",
                    "location",
                ),
            },
        ),
        (
            "Programación",
            {
                "fields": (
                    "starts_at",
                ),
            },
        ),
        (
            "Información del sistema",
            {
                "fields": (
                    "created_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )