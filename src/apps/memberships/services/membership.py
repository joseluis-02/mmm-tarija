from __future__ import annotations

from uuid import UUID

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.churches.models import Church
from apps.memberships.choices import MembershipStatus
from apps.memberships.models import Membership


User = get_user_model()


class MembershipService:
    """
    Gestiona las solicitudes y relaciones institucionales
    entre usuarios e iglesias.
    """

    @staticmethod
    @transaction.atomic
    def request(
        *,
        user_id: UUID,
        church_id: UUID,
    ) -> Membership:
        """
        Registra una solicitud de pertenencia a una iglesia.
        """

        # Bloqueamos al usuario para serializar sus solicitudes.
        user = User.objects.select_for_update().get(
            pk=user_id,
        )

        if not user.is_email_verified:
            raise ValidationError(
                "Debes verificar tu correo electrónico antes "
                "de solicitar una membresía."
            )

        church = Church.objects.get(
            pk=church_id,
            is_active=True,
        )

        existing_membership = Membership.objects.filter(
            user=user,
            status__in=[
                MembershipStatus.PENDING,
                MembershipStatus.ACTIVE,
                MembershipStatus.SUSPENDED,
            ],
        ).exists()

        if existing_membership:
            raise ValidationError(
                "Ya tienes una solicitud o membresía vigente."
            )

        membership = Membership(
            user=user,
            church=church,
            status=MembershipStatus.PENDING,
        )

        membership.full_clean()
        membership.save()

        return membership

    @staticmethod
    @transaction.atomic
    def approve(
        *,
        membership_id: UUID,
        reviewer_id: UUID,
    ) -> Membership:
        """
        Aprueba una solicitud de membresía.
        """

        membership = Membership.objects.get(
            pk=membership_id,
        )

        # Bloqueamos al usuario para evitar aprobaciones
        # concurrentes de diferentes solicitudes.
        User.objects.select_for_update().get(
            pk=membership.user_id,
        )

        membership = Membership.objects.select_for_update().get(
            pk=membership_id,
        )

        if membership.status != MembershipStatus.PENDING:
            raise ValidationError(
                "Solamente se pueden aprobar solicitudes pendientes."
            )

        if not membership.church.is_active:
            raise ValidationError(
                "No se puede aprobar una solicitud de una iglesia inactiva."
            )

        membership.status = MembershipStatus.ACTIVE
        membership.reviewed_by_id = reviewer_id
        membership.reviewed_at = timezone.now()
        membership.rejection_reason = ""

        membership.full_clean()
        membership.save(
            update_fields=[
                "status",
                "reviewed_by",
                "reviewed_at",
                "rejection_reason",
                "updated_at",
            ]
        )

        return membership

    @staticmethod
    @transaction.atomic
    def reject(
        *,
        membership_id: UUID,
        reviewer_id: UUID,
        reason: str = "",
    ) -> Membership:
        """
        Rechaza una solicitud de membresía.
        """

        membership = Membership.objects.select_for_update().get(
            pk=membership_id,
        )

        if membership.status != MembershipStatus.PENDING:
            raise ValidationError(
                "Solamente se pueden rechazar solicitudes pendientes."
            )

        membership.status = MembershipStatus.REJECTED
        membership.reviewed_by_id = reviewer_id
        membership.reviewed_at = timezone.now()
        membership.rejection_reason = reason.strip()

        membership.full_clean()
        membership.save(
            update_fields=[
                "status",
                "reviewed_by",
                "reviewed_at",
                "rejection_reason",
                "updated_at",
            ]
        )

        return membership

    @staticmethod
    @transaction.atomic
    def suspend(
        *,
        membership_id: UUID,
    ) -> Membership:
        """
        Suspende una membresía activa.
        """

        membership = Membership.objects.select_for_update().get(
            pk=membership_id,
        )

        if membership.status != MembershipStatus.ACTIVE:
            raise ValidationError(
                "Solamente se pueden suspender membresías activas."
            )

        membership.status = MembershipStatus.SUSPENDED

        membership.full_clean()
        membership.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        return membership

    @staticmethod
    @transaction.atomic
    def end(
        *,
        membership_id: UUID,
    ) -> Membership:
        """
        Finaliza una membresía activa o suspendida.
        """

        membership = Membership.objects.select_for_update().get(
            pk=membership_id,
        )

        if membership.status not in (
            MembershipStatus.ACTIVE,
            MembershipStatus.SUSPENDED,
        ):
            raise ValidationError(
                "Solamente se pueden finalizar membresías activas "
                "o suspendidas."
            )

        membership.status = MembershipStatus.ENDED
        membership.ended_at = timezone.now()

        membership.full_clean()
        membership.save(
            update_fields=[
                "status",
                "ended_at",
                "updated_at",
            ]
        )

        return membership