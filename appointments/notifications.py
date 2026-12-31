import logging

from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse
from django.utils import timezone

logger = logging.getLogger(__name__)


def send_appointment_confirmation(appointment, request=None):
    """Email the client when their appointment is scheduled. Never blocks scheduling."""
    email_address = appointment.client.email
    if not email_address:
        return False
    local_start = timezone.localtime(appointment.scheduled_start)
    portal_path = reverse("portal:home", args=[appointment.client.access_token])
    portal_url = request.build_absolute_uri(portal_path) if request else portal_path
    technician = appointment.technician
    technician_name = (
        (technician.get_full_name() or technician.username) if technician else "Por asignar"
    )
    address = appointment.service_address or appointment.client.address or "—"
    body = "\n".join(
        [
            f"Hola {appointment.client.name},",
            "",
            "Tu cita con Tecnilan quedó confirmada:",
            f"Fecha: {local_start:%d/%m/%Y}",
            f"Hora: {local_start:%H:%M}",
            f"Técnico: {technician_name}",
            f"Dirección: {address}",
            "",
            "Podés ver tus citas, la lista de compras y comentarios acá:",
            portal_url,
            "",
            "Si necesitás reprogramar o cancelar, contactanos al 3188106194.",
            "",
            "Tecnilan",
        ]
    )
    try:
        send_mail(
            "Cita confirmada — Tecnilan",
            body,
            getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@tecnilan.local"),
            [email_address],
            fail_silently=False,
        )
        return True
    except Exception:
        logger.exception("No se pudo enviar el correo de confirmación de la cita")
        return False
