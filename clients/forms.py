from django import forms
from django.core.exceptions import ValidationError

from .models import Client, Equipment
from .services import normalize_phone


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        exclude = ("access_token", "active", "created_at", "updated_at")
        labels = {
            "name": "Nombre",
            "phone": "Teléfono",
            "alt_phone": "Teléfono alternativo",
            "email": "Correo electrónico",
            "address": "Dirección",
            "city": "Ciudad",
            "neighborhood": "Barrio",
            "preferred_channel": "Canal preferido",
            "internal_notes": "Notas internas",
        }
        error_messages = {
            "phone": {"unique": "Ya existe un cliente con este teléfono."},
        }
        widgets = {
            "internal_notes": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_phone(self):
        phone = normalize_phone(self.cleaned_data.get("phone"))
        if not phone:
            raise ValidationError("El teléfono es obligatorio.")
        return phone

    def validate_unique(self):
        try:
            super().validate_unique()
        except ValidationError as error:
            if "phone" in error.error_dict:
                raise ValidationError({"phone": "Ya existe un cliente con este teléfono."})
            raise


class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ("appliance_type", "brand", "model", "serial_number")
        labels = {
            "appliance_type": "Tipo de electrodoméstico",
            "brand": "Marca",
            "model": "Modelo",
            "serial_number": "Número de serie",
        }
