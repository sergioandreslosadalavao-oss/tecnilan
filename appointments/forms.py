from datetime import datetime

from django import forms
from django.utils import timezone

from accounts.models import User
from .models import Appointment, Comment, PurchaseItem
from .services import (
    fits_opening_hours,
    get_agenda_config,
    has_schedule_conflict,
)


class AppointmentForm(forms.ModelForm):
    scheduled_date = forms.DateField(
        label="Fecha",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    scheduled_time = forms.TimeField(
        label="Hora",
        widget=forms.TimeInput(attrs={"type": "time"}),
    )
    technician = forms.ModelChoiceField(
        label="Técnico",
        queryset=User.objects.none(),
        required=False,
    )

    class Meta:
        model = Appointment
        fields = (
            "client",
            "equipment",
            "technician",
            "scheduled_date",
            "scheduled_time",
            "estimated_duration_minutes",
            "service_address",
        )
        labels = {
            "client": "Cliente",
            "equipment": "Equipo",
            "estimated_duration_minutes": "Duración estimada (minutos)",
            "service_address": "Dirección del servicio",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["technician"].queryset = User.objects.filter(is_active=True)
        self.fields["estimated_duration_minutes"].initial = (
            get_agenda_config().default_duration_minutes
        )
        self.fields["estimated_duration_minutes"].min_value = 15
        if self.instance.pk:
            local_start = timezone.localtime(self.instance.scheduled_start)
            self.fields["scheduled_date"].initial = local_start.date()
            self.fields["scheduled_time"].initial = local_start.time()

    def clean(self):
        cleaned = super().clean()
        date = cleaned.get("scheduled_date")
        time_value = cleaned.get("scheduled_time")
        if date and time_value:
            moment = timezone.make_aware(
                datetime.combine(date, time_value), timezone.get_current_timezone()
            )
            duration = cleaned.get(
                "estimated_duration_minutes"
            ) or get_agenda_config().default_duration_minutes
            if not fits_opening_hours(moment, duration):
                self.add_error(
                    "scheduled_time",
                    "El horario está fuera del horario de atención configurado.",
                )
            elif has_schedule_conflict(
                cleaned.get("technician"),
                moment,
                duration,
                exclude_pk=self.instance.pk,
            ):
                self.add_error(
                    "scheduled_time",
                    "El técnico ya tiene una cita que se cruza con este horario.",
                )
            else:
                cleaned["scheduled_start"] = moment
        return cleaned

    def save(self, commit=True):
        appointment = super().save(commit=False)
        appointment.scheduled_start = self.cleaned_data["scheduled_start"]
        if appointment.estimated_duration_minutes is None:
            appointment.estimated_duration_minutes = (
                get_agenda_config().default_duration_minutes
            )
        if commit:
            appointment.save()
        return appointment


class ClosureForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = (
            "diagnosis",
            "work_performed",
            "recommendations",
            "actual_duration_minutes",
        )
        labels = {
            "diagnosis": "Diagnóstico",
            "work_performed": "Trabajo realizado",
            "recommendations": "Recomendaciones",
            "actual_duration_minutes": "Duración real (minutos)",
        }
        widgets = {
            "diagnosis": forms.Textarea(attrs={"rows": 3}),
            "work_performed": forms.Textarea(attrs={"rows": 3}),
            "recommendations": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["actual_duration_minutes"].min_value = 1


class PurchaseItemForm(forms.ModelForm):
    class Meta:
        model = PurchaseItem
        fields = ("description", "quantity")
        labels = {
            "description": "Descripción",
            "quantity": "Cantidad",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["quantity"].min_value = 1
        self.fields["quantity"].initial = 1


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("body",)
        labels = {"body": "Comentario"}
        widgets = {"body": forms.Textarea(attrs={"rows": 2})}
