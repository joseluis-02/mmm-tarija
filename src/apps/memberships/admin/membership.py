from __future__ import annotations

from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from apps.memberships.choices import MembershipStatus
from apps.memberships.models import Membership
from apps.memberships.services import MembershipService


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "church",
        "status",
        "requested_at",
        "reviewed_by",
        "reviewed_at",
    )

    list_filter = (
        "status",
        "church",
        "requested_at",
    )

    search_fields = (
        "user__email",
        "user__username",
        "church__name",
    )

    readonly_fields = (
        "id",
        "user",
        "church",
        "status",
        "reviewed_by",
        "requested_at",
        "reviewed_at",
        "ended_at",
        "rejection_reason",
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Información de la membresía",
            {
                "fields": (
                    "id",
                    "user",
                    "church",
                    "status",
                ),
            },
        ),
        (
            "Revisión administrativa",
            {
                "fields": (
                    "reviewed_by",
                    "reviewed_at",
                    "rejection_reason",
                ),
            },
        ),
        (
            "Historial",
            {
                "fields": (
                    "requested_at",
                    "ended_at",
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )

    list_select_related = (
        "user",
        "church",
        "reviewed_by",
    )

    ordering = (
        "-requested_at",
    )

    list_per_page = 25

    actions = (
        "approve_memberships",
        "reject_memberships",
    )

    @admin.action(description="Aprobar solicitudes seleccionadas")
    def approve_memberships(self, request, queryset):
        pending_ids = queryset.filter(
            status=MembershipStatus.PENDING,
        ).values_list("id", flat=True)

        approved = 0
        errors = 0

        for membership_id in pending_ids.iterator():
            try:
                MembershipService.approve(
                    membership_id=membership_id,
                    reviewer_id=request.user.pk,
                )
                approved += 1

            except (ValidationError, Membership.DoesNotExist) as exc:
                errors += 1

                self.message_user(
                    request,
                    f"Solicitud {membership_id}: {exc}",
                    level=messages.ERROR,
                )

        if approved:
            self.message_user(
                request,
                f"Se aprobaron correctamente {approved} solicitudes.",
                level=messages.SUCCESS,
            )

        if errors:
            self.message_user(
                request,
                f"No se pudieron aprobar {errors} solicitudes.",
                level=messages.WARNING,
            )

    @admin.action(description="Rechazar solicitudes seleccionadas")
    def reject_memberships(self, request, queryset):
        pending_ids = queryset.filter(
            status=MembershipStatus.PENDING,
        ).values_list("id", flat=True)

        rejected = 0
        errors = 0

        for membership_id in pending_ids.iterator():
            try:
                MembershipService.reject(
                    membership_id=membership_id,
                    reviewer_id=request.user.pk,
                )
                rejected += 1

            except (ValidationError, Membership.DoesNotExist) as exc:
                errors += 1

                self.message_user(
                    request,
                    f"Solicitud {membership_id}: {exc}",
                    level=messages.ERROR,
                )

        if rejected:
            self.message_user(
                request,
                f"Se rechazaron correctamente {rejected} solicitudes.",
                level=messages.SUCCESS,
            )

        if errors:
            self.message_user(
                request,
                f"No se pudieron rechazar {errors} solicitudes.",
                level=messages.WARNING,
            )

    def has_add_permission(self, request):
        return False