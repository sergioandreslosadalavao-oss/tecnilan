from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = "Exporta los datos de la base a un archivo JSON de respaldo."

    def add_arguments(self, parser):
        parser.add_argument(
            "--output",
            help="Ruta del archivo de salida (por defecto backups/tecnilan-<fecha>.json)",
        )

    def handle(self, *args, **options):
        output = options.get("output")
        if not output:
            backup_dir = Path(settings.BASE_DIR) / "backups"
            backup_dir.mkdir(exist_ok=True)
            stamp = timezone.localtime().strftime("%Y%m%d-%H%M%S")
            output = backup_dir / f"tecnilan-{stamp}.json"
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as fh:
            call_command("dumpdata", exclude=["sessions"], stdout=fh)
        self.stdout.write(self.style.SUCCESS(f"Respaldo escrito en {output_path}"))
