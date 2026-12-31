from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Envía un correo de prueba para verificar la configuración SMTP."

    def add_arguments(self, parser):
        parser.add_argument("recipient", help="Correo destinatario de la prueba")

    def handle(self, *args, **options):
        recipient = options["recipient"]
        try:
            send_mail(
                "Prueba de correo — Tecnilan",
                "Si recibís este correo, el envío SMTP de Tecnilan está configurado correctamente.",
                settings.DEFAULT_FROM_EMAIL,
                [recipient],
                fail_silently=False,
            )
        except Exception as error:
            self.stderr.write(self.style.ERROR(f"Error enviando el correo: {error}"))
            return
        self.stdout.write(self.style.SUCCESS(f"Correo de prueba enviado a {recipient}"))
