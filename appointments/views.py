from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import admin_required
from service_requests.models import ServiceRequest
from .forms import (
    AppointmentForm,
    ClosureForm,
    CommentForm,
    PurchaseItemForm,
)
from .models import Appointment, PurchaseItem
from .notifications import send_appointment_confirmation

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
        send_appointment_confirmation(appointment, request=request)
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


def _visible_appointment(request, pk):
    appointment = get_object_or_404(
        Appointment.objects.select_related("client", "technician", "equipment"), pk=pk
    )
    if not request.user.can_manage_agenda():
        if appointment.technician_id != request.user.pk:
            raise PermissionDenied
    return appointment


@login_required
def appointment_detail(request, pk):
    appointment = _visible_appointment(request, pk)
    is_admin = request.user.can_manage_agenda()
    return render(
        request,
        "appointments/appointment_detail.html",
        {
            "appointment": appointment,
            "is_admin": is_admin,
            "closure_form": ClosureForm(instance=appointment),
            "purchase_form": PurchaseItemForm(),
            "comment_form": CommentForm(),
            "can_edit": is_admin
            or appointment.status != Appointment.Status.CANCELLED,
        },
    )


@login_required
@require_POST
def appointment_closure(request, pk):
    appointment = _visible_appointment(request, pk)
    if (
        not request.user.can_manage_agenda()
        and appointment.status == Appointment.Status.CANCELLED
    ):
        raise PermissionDenied
    form = ClosureForm(request.POST, instance=appointment)
    if form.is_valid():
        form.save()
        messages.success(request, "Cierre del servicio guardado.")
    else:
        messages.error(request, "Revisa los datos del cierre del servicio.")
    return redirect("appointments:detail", pk=appointment.pk)


@login_required
@require_POST
def purchase_add(request, pk):
    appointment = _visible_appointment(request, pk)
    if appointment.status == Appointment.Status.CANCELLED:
        raise PermissionDenied
    form = PurchaseItemForm(request.POST)
    if form.is_valid():
        item = form.save(commit=False)
        item.appointment = appointment
        item.created_by = request.user
        item.save()
        messages.success(request, "Ítem agregado a la lista de compras.")
    else:
        messages.error(request, "Ítem inválido.")
    return redirect("appointments:detail", pk=appointment.pk)


@login_required
@require_POST
def purchase_delete(request, pk, item_pk):
    appointment = _visible_appointment(request, pk)
    item = get_object_or_404(PurchaseItem, pk=item_pk, appointment=appointment)
    item.delete()
    messages.success(request, "Ítem eliminado.")
    return redirect("appointments:detail", pk=appointment.pk)


@login_required
@require_POST
def comment_add(request, pk):
    appointment = _visible_appointment(request, pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.appointment = appointment
        comment.author_user = request.user
        comment.save()
        messages.success(request, "Comentario agregado.")
    else:
        messages.error(request, "El comentario no puede estar vacío.")
    return redirect("appointments:detail", pk=appointment.pk)
