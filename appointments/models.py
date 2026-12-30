from django.conf import settings
from django.db import models
from django.db.models import F, Q

from clients.models import Client, Equipment
from service_requests.models import ServiceRequest


class Appointment(models.Model):
    class Status(models.TextChoices):
        WAITING = "waiting", "En espera"
        IN_PROGRESS = "in_progress", "En proceso"
        DONE = "done", "Terminada"
        CANCELLED = "cancelled", "Cancelada"

    client = models.ForeignKey(
        Client, on_delete=models.PROTECT, related_name="appointments"
    )
    service_request = models.OneToOneField(
        ServiceRequest,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="appointment",
    )
    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="appointments",
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="appointments_assigned",
    )
    scheduled_start = models.DateTimeField()
    estimated_duration_minutes = models.PositiveIntegerField(null=True, blank=True)
    actual_duration_minutes = models.PositiveIntegerField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.WAITING
    )
    service_address = models.CharField(max_length=255, blank=True)
    diagnosis = models.TextField(blank=True)
    work_performed = models.TextField(blank=True)
    recommendations = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="appointments_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["scheduled_start"]

    def __str__(self):
        return f"Cita #{self.pk} - {self.client.name} ({self.get_status_display()})"


class Comment(models.Model):
    appointment = models.ForeignKey(
        Appointment, on_delete=models.CASCADE, related_name="comments"
    )
    author_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="comments",
    )
    author_client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="comments",
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(author_user__isnull=False, author_client__isnull=True)
                    | Q(author_user__isnull=True, author_client__isnull=False)
                ),
                name="comment_exactly_one_author",
            )
        ]

    def __str__(self):
        return f"Comentario de {self.author_user or self.author_client}"


class PurchaseItem(models.Model):
    appointment = models.ForeignKey(
        Appointment, on_delete=models.CASCADE, related_name="purchase_items"
    )
    description = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="purchase_items_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.description


class OpeningHours(models.Model):
    class Weekday(models.IntegerChoices):
        MONDAY = 0, "Lunes"
        TUESDAY = 1, "Martes"
        WEDNESDAY = 2, "Miércoles"
        THURSDAY = 3, "Jueves"
        FRIDAY = 4, "Viernes"
        SATURDAY = 5, "Sábado"
        SUNDAY = 6, "Domingo"

    weekday = models.PositiveSmallIntegerField(choices=Weekday.choices)
    opens_at = models.TimeField()
    closes_at = models.TimeField()

    class Meta:
        ordering = ["weekday", "opens_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(closes_at__gt=F("opens_at")),
                name="opening_hours_closes_after_opens",
            )
        ]

    def __str__(self):
        return (
            f"{self.get_weekday_display()} "
            f"{self.opens_at:%H:%M}-{self.closes_at:%H:%M}"
        )


class AgendaConfig(models.Model):
    """Editable scheduling configuration (single row, pk=1)."""

    default_duration_minutes = models.PositiveIntegerField(default=60)
    buffer_minutes = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Configuración de agenda"
        verbose_name_plural = "Configuración de agenda"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Duración {self.default_duration_minutes} min, margen {self.buffer_minutes} min"
