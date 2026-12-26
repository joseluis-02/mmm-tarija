from django.contrib import admin

from apps.announcements.models import Announcement


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "publication_status",
        "starts_at",
        "ends_at",
        "display_order",
        "created_at",
    )

    list_display_links = ("title",)

    list_filter = (
        "is_published",
        "starts_at",
        "ends_at",
    )

    search_fields = (
        "title",
        "content",
    )

    list_editable = (
        "display_order",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = (
        "display_order",
        "-created_at",
    )

    date_hierarchy = "starts_at"

    list_per_page = 25

    fieldsets = (
        (
            "Información del aviso",
            {
                "fields": (
                    "title",
                    "content",
                ),
            },
        ),
        (
            "Publicación",
            {
                "fields": (
                    "is_published",
                    "starts_at",
                    "ends_at",
                    "display_order",
                ),
            },
        ),
        (
            "Auditoría",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )

    @admin.display(
        description="Estado",
        ordering="is_published",
    )
    def publication_status(self, obj: Announcement) -> str:
        if not obj.is_published:
            return "Borrador"

        return "Publicado"
