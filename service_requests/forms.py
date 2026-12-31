from django import forms
from django.utils import timezone

from clients.models import Client, Equipment
from clients.services import normalize_phone
from .models import ServiceRequest

APPLIANCE_LABELS = {
    "name": "Nombre completo",
    "phone": "Teléfono",
    "email": "Correo electrónico (opcional)",
    "appliance_type": "Tipo de electrodoméstico",
    "brand": "Marca",
    "model": "Modelo",
    "serial_number": "Número de serie (opcional)",
    "problem_description": "Cuéntanos qué pasa con el electrodoméstico",
    "service_address": "Dirección del servicio",
    "preferred_date": "Fecha preferida",
    "preferred_time_slot": "Horario preferido",
    "channel": "Canal de contacto",
    "data_consent": "Autorizo el tratamiento de mis datos personales conforme a la Ley 1581 de 2012.",
}


class PublicRequestForm(forms.Form):
    name = forms.CharField(max_length=150, label=APPLIANCE_LABELS["name"])
    phone = forms.CharField(max_length=30, label=APPLIANCE_LABELS["phone"])
    email = forms.EmailField(required=False, label=APPLIANCE_LABELS["email"])
    appliance_type = forms.CharField(max_length=100, label=APPLIANCE_LABELS["appliance_type"])
    brand = forms.CharField(max_length=100, required=False, label=APPLIANCE_LABELS["brand"])
    model = forms.CharField(max_length=100, required=False, label=APPLIANCE_LABELS["model"])
    serial_number = forms.CharField(
        max_length=100, required=False, label=APPLIANCE_LABELS["serial_number"]
    )
    problem_description = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 4}),
        label=APPLIANCE_LABELS["problem_description"],
    )
    service_address = forms.CharField(
        max_length=255, required=False, label=APPLIANCE_LABELS["service_address"]
    )
    preferred_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
        label=APPLIANCE_LABELS["preferred_date"],
    )
    preferred_time_slot = forms.ChoiceField(
        required=False,
        choices=[("", "Sin preferencia")] + list(ServiceRequest.TimeSlot.choices),
        label=APPLIANCE_LABELS["preferred_time_slot"],
    )
    data_consent = forms.BooleanField(
        required=True, label=APPLIANCE_LABELS["data_consent"]
    )

    def clean_phone(self):
        phone = normalize_phone(self.cleaned_data.get("phone"))
        if not phone:
            raise forms.ValidationError("El teléfono es obligatorio.")
        return phone

    def clean_preferred_date(self):
        preferred_date = self.cleaned_data.get("preferred_date")
        if preferred_date and preferred_date < timezone.localdate():
            raise forms.ValidationError("La fecha preferida no puede ser en el pasado.")
        return preferred_date

    def save(self):
        data = self.cleaned_data
        client, _ = Client.objects.get_or_create(
            phone=data["phone"],
            defaults={
                "name": data["name"],
                "email": data["email"],
                "address": data["service_address"],
            },
        )
        if data["email"] and not client.email:
            client.email = data["email"]
            client.save(update_fields=["email", "updated_at"])
        equipment_lookup = {
            "client": client,
            "appliance_type": data["appliance_type"],
            "brand": data["brand"],
            "model": data["model"],
            "serial_number": data["serial_number"],
        }
        equipment, _ = Equipment.objects.get_or_create(**equipment_lookup)
        return ServiceRequest.objects.create(
            client=client,
            equipment=equipment,
            channel=ServiceRequest.Channel.WEB,
            problem_description=data["problem_description"],
            service_address=data["service_address"],
            preferred_date=data["preferred_date"],
            preferred_time_slot=data["preferred_time_slot"],
            data_consent=True,
            data_consent_at=timezone.now(),
        )


class StaffRequestForm(forms.Form):
    name = forms.CharField(max_length=150, label=APPLIANCE_LABELS["name"])
    phone = forms.CharField(max_length=30, label=APPLIANCE_LABELS["phone"])
    email = forms.EmailField(required=False, label=APPLIANCE_LABELS["email"])
    channel = forms.ChoiceField(
        choices=ServiceRequest.Channel.choices, label=APPLIANCE_LABELS["channel"]
    )
    appliance_type = forms.CharField(max_length=100, label=APPLIANCE_LABELS["appliance_type"])
    brand = forms.CharField(max_length=100, required=False, label=APPLIANCE_LABELS["brand"])
    model = forms.CharField(max_length=100, required=False, label=APPLIANCE_LABELS["model"])
    serial_number = forms.CharField(
        max_length=100, required=False, label=APPLIANCE_LABELS["serial_number"]
    )
    problem_description = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 4}),
        label=APPLIANCE_LABELS["problem_description"],
    )
    service_address = forms.CharField(
        max_length=255, required=False, label=APPLIANCE_LABELS["service_address"]
    )
    preferred_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
        label=APPLIANCE_LABELS["preferred_date"],
    )
    preferred_time_slot = forms.ChoiceField(
        required=False,
        choices=[("", "Sin preferencia")] + list(ServiceRequest.TimeSlot.choices),
        label=APPLIANCE_LABELS["preferred_time_slot"],
    )

    def clean_phone(self):
        phone = normalize_phone(self.cleaned_data.get("phone"))
        if not phone:
            raise forms.ValidationError("El teléfono es obligatorio.")
        return phone

    def save(self, user):
        data = self.cleaned_data
        client, _ = Client.objects.get_or_create(
            phone=data["phone"],
            defaults={
                "name": data["name"],
                "email": data["email"],
                "address": data["service_address"],
            },
        )
        if data["email"] and not client.email:
            client.email = data["email"]
            client.save(update_fields=["email", "updated_at"])
        equipment_lookup = {
            "client": client,
            "appliance_type": data["appliance_type"],
            "brand": data["brand"],
            "model": data["model"],
            "serial_number": data["serial_number"],
        }
        equipment, _ = Equipment.objects.get_or_create(**equipment_lookup)
        return ServiceRequest.objects.create(
            client=client,
            equipment=equipment,
            channel=data["channel"],
            problem_description=data["problem_description"],
            service_address=data["service_address"],
            preferred_date=data["preferred_date"],
            preferred_time_slot=data["preferred_time_slot"],
            created_by=user,
        )
