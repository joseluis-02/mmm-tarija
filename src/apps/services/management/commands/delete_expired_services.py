from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.services.models import SpecialService


class Command(BaseCommand):
    help = "Elimina los servicios especiales que superaron su tiempo de conservación."

    def handle(self, *args, **options):
        retention_hours = settings.SPECIAL_SERVICE_RETENTION_HOURS

        expiration_date = timezone.now() - timedelta(
            hours=retention_hours
        )

        expired_services = SpecialService.objects.filter(
            created_at__lte=expiration_date
        )

        deleted_count, _ = expired_services.delete()

        self.stdout.write(
            self.style.SUCCESS(
                f"Proceso completado. Registros eliminados: {deleted_count}. "
                f"Tiempo de conservación: {retention_hours} horas."
            )
        )