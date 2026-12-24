import secrets

from django.db import models


def generate_access_token():
    return secrets.token_urlsafe(32)


class Client(models.Model):
    class PreferredChannel(models.TextChoices):
        WHATSAPP = "whatsapp", "WhatsApp"
        CALL = "call", "Llamada"
        WEB = "web", "Web"

    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=30, unique=True)
    alt_phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    neighborhood = models.CharField(max_length=100, blank=True)
    preferred_channel = models.CharField(
        max_length=20,
        choices=PreferredChannel.choices,
        default=PreferredChannel.WHATSAPP,
    )
    internal_notes = models.TextField(blank=True)
    access_token = models.CharField(
        max_length=64, unique=True, default=generate_access_token, editable=False
    )
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.phone})"


class Equipment(models.Model):
    client = models.ForeignKey(
        Client, on_delete=models.CASCADE, related_name="equipment"
    )
    appliance_type = models.CharField(max_length=100)
    brand = models.CharField(max_length=100, blank=True)
    model = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["appliance_type", "brand", "model"]

    def __str__(self):
        parts = [self.appliance_type, self.brand, self.model]
        return " ".join(part for part in parts if part)
