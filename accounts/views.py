from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from appointments.models import Appointment
from service_requests.models import ServiceRequest


@login_required
def home(request):
    if request.user.can_manage_agenda():
        pending_requests = ServiceRequest.objects.filter(
            status=ServiceRequest.Status.PENDING_REVIEW
        ).count()
        appointments = (
            Appointment.objects.exclude(status=Appointment.Status.CANCELLED)
            .select_related("client", "technician")
            .order_by("scheduled_start")[:10]
        )
    else:
        pending_requests = None
        appointments = (
            Appointment.objects.filter(technician=request.user)
            .exclude(status=Appointment.Status.CANCELLED)
            .select_related("client", "technician")
            .order_by("scheduled_start")[:10]
        )

    return render(
        request,
        "accounts/home.html",
        {"pending_requests": pending_requests, "appointments": appointments},
    )


def contact(request):
    return render(request, "accounts/contact.html")
