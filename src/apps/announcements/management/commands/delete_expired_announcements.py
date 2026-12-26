from __future__ import annotations

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.announcements.models import Announcement


class Command(BaseCommand):
    help = "Elimina los avisos vencidos hace más de 24 horas."

    def handle(self, *args, **options):
        expiration_limit = timezone.now() - timedelta(days=1)

        expired_announcements = Announcement.objects.filter(
            ends_at__lte=expiration_limit,
        )

        total_announcements = expired_announcements.count()

        if total_announcements == 0:
            self.stdout.write(
                self.style.SUCCESS(
                    "No hay avisos vencidos que requieran eliminación."
                )
            )
            return

        deleted_count, deleted_details = expired_announcements.delete()

        self.stdout.write(
            self.style.SUCCESS(
                f"Se eliminaron {total_announcements} avisos vencidos."
            )
        )

        self.stdout.write(
            f"Total de registros eliminados: {deleted_count}."
        )