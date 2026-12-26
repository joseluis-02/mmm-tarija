from django.contrib import admin

from apps.users.models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """Configuración administrativa del modelo User."""

    list_display = (
        "email",
        "is_email_verified",
        "is_active",
        "is_staff",
        "date_joined",
        "last_login",
    )

    list_filter = (
        "is_active",
        "is_staff",
        "is_superuser",
        "email_verified_at",
        "date_joined",
    )

    search_fields = (
        "email",
    )

    ordering = (
        "-date_joined",
    )

    date_hierarchy = "date_joined"

    readonly_fields = (
        "id",
        "date_joined",
        "last_login",
    )

    exclude = (
        "password",
    )

    fieldsets = (
        (
            "Información de la cuenta",
            {
                "fields": (
                    "id",
                    "email",
                    "email_verified_at",
                ),
            },
        ),
        (
            "Estado de la cuenta",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                ),
            },
        ),
        (
            "Permisos",
            {
                "fields": (
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (
            "Información de registro",
            {
                "fields": (
                    "date_joined",
                    "last_login",
                ),
            },
        ),
    )

    def save_model(self, request, obj, form, change):
        """Garantiza que las cuentas creadas desde el admin no tengan contraseña."""

        if not change:
            obj.set_unusable_password()

        super().save_model(request, obj, form, change)