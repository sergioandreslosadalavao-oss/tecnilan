from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import admin_required
from service_requests.models import ServiceRequest
from .forms import AppointmentForm
from .models import Appointment

TECHNICIAN_ALLOWED_STATUSES = {
    Appointment.Status.IN_PROGRESS,
    Appointment.Status.DONE,
}


@login_required
def agenda(request):
    is_admin = request.user.can_manage_agenda()
    appointments = Appointment.objects.select_related(
        "client", "technician", "equipment"
    )
    if not is_admin:
        appointments = appointments.filter(technician=request.user)
    return render(
        request,
        "appointments/agenda.html",
        {
            "appointments": appointments,
            "is_admin": is_admin,
            "status_choices": Appointment.Status.choices,
            "technician_statuses": TECHNICIAN_ALLOWED_STATUSES,
        },
    )


@admin_required
def appointment_create(request):
    service_request = None
    request_pk = request.GET.get("solicitud") or request.POST.get("solicitud")
    if request_pk:
        service_request = get_object_or_404(
            ServiceRequest, pk=request_pk, status=ServiceRequest.Status.PENDING_REVIEW
        )
    form = AppointmentForm(request.POST or None)
    if service_request is not None:
        if request.method == "GET":
            form.initial["client"] = service_request.client_id
            form.initial["equipment"] = service_request.equipment_id
            form.initial["service_address"] = service_request.service_address
    if request.method == "POST" and form.is_valid():
        appointment = form.save(commit=False)
        if service_request is not None:
            appointment.service_request = service_request
            appointment.client = service_request.client
            if appointment.equipment is None:
                appointment.equipment = service_request.equipment
        appointment.created_by = request.user
        appointment.save()
        if service_request is not None:
            service_request.status = ServiceRequest.Status.CONFIRMED
            service_request.save(update_fields=["status", "updated_at"])
        messages.success(request, "Cita agendada correctamente.")
        return redirect("appointments:list")
    return render(
        request,
        "appointments/appointment_form.html",
        {
            "form": form,
            "service_request": service_request,
            "title": "Agendar cita",
        },
    )


@admin_required
def appointment_edit(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    form = AppointmentForm(request.POST or None, instance=appointment)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Cita actualizada correctamente.")
        return redirect("appointments:list")
    return render(
        request,
        "appointments/appointment_form.html",
        {"form": form, "appointment": appointment, "title": "Editar cita"},
    )


@admin_required
@require_POST
def appointment_cancel(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    appointment.status = Appointment.Status.CANCELLED
    appointment.save(update_fields=["status", "updated_at"])
    messages.success(request, "Cita cancelada.")
    return redirect("appointments:list")


@login_required
@require_POST
def appointment_status(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    new_status = request.POST.get("status")
    is_admin = request.user.can_manage_agenda()
    if not is_admin:
        if appointment.technician_id != request.user.pk:
            raise PermissionDenied
        if appointment.status == Appointment.Status.CANCELLED:
            raise PermissionDenied
        if new_status not in TECHNICIAN_ALLOWED_STATUSES:
            raise PermissionDenied
    if new_status not in {value for value, _ in Appointment.Status.choices}:
        messages.error(request, "Estado inválido.")
        return redirect("appointments:list")
    appointment.status = new_status
    appointment.save(update_fields=["status", "updated_at"])
    messages.success(request, "Estado actualizado.")
    return redirect("appointments:list")
