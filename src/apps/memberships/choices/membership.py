from __future__ import annotations

from django.db import models


class MembershipStatus(models.TextChoices):
    PENDING = "PENDING", "Pendiente"
    ACTIVE = "ACTIVE", "Activa"
    REJECTED = "REJECTED", "Rechazada"
    SUSPENDED = "SUSPENDED", "Suspendida"
    ENDED = "ENDED", "Finalizada"