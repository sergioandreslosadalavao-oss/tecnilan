from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import admin_required
from .forms import PublicRequestForm, StaffRequestForm
from .models import ServiceRequest


def public_create(request):
    form = PublicRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("service_requests:public_sent")
    return render(request, "service_requests/public_form.html", {"form": form})


def public_sent(request):
    return render(request, "service_requests/public_sent.html")


@admin_required
def request_list(request):
    requests = ServiceRequest.objects.select_related("client", "equipment")
    return render(
        request, "service_requests/request_list.html", {"requests": requests}
    )


@admin_required
def request_create(request):
    form = StaffRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save(user=request.user)
        messages.success(request, "Solicitud registrada correctamente.")
        return redirect("service_requests:list")
    return render(
        request,
        "service_requests/request_form.html",
        {"form": form, "title": "Registrar solicitud"},
    )


@admin_required
@require_POST
def request_discard(request, pk):
    service_request = get_object_or_404(
        ServiceRequest, pk=pk, status=ServiceRequest.Status.PENDING_REVIEW
    )
    service_request.status = ServiceRequest.Status.DISCARDED
    service_request.save(update_fields=["status", "updated_at"])
    messages.success(request, "Solicitud descartada.")
    return redirect("service_requests:list")
