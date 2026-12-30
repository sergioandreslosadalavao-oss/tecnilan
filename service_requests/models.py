from django.conf import settings
from django.db import models

from clients.models import Client, Equipment


class ServiceRequest(models.Model):
    class Channel(models.TextChoices):
        WEB = "web", "Web"
        CALL = "call", "Llamada"
        WHATSAPP = "whatsapp", "WhatsApp"

    class TimeSlot(models.TextChoices):
        MORNING = "mañana", "Mañana"
        AFTERNOON = "tarde", "Tarde"

    class Status(models.TextChoices):
        PENDING_REVIEW = "pending_review", "Pendiente de revisión"
        CONFIRMED = "confirmed", "Confirmada"
        DISCARDED = "discarded", "Descartada"

    client = models.ForeignKey(
        Client, on_delete=models.PROTECT, related_name="service_requests"
    )
    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="service_requests",
    )
    channel = models.CharField(max_length=20, choices=Channel.choices)
    problem_description = models.TextField()
    service_address = models.CharField(max_length=255, blank=True)
    preferred_date = models.DateField(null=True, blank=True)
    preferred_time_slot = models.CharField(
        max_length=50, blank=True, choices=TimeSlot.choices
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING_REVIEW
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="service_requests_created",
    )
    data_consent = models.BooleanField(default=False)
    data_consent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Solicitud #{self.pk} - {self.client.name}"
