from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from appointments.forms import CommentForm
from appointments.models import Appointment
from .models import Client


def _get_client(token):
    return get_object_or_404(Client, access_token=token, active=True)


@never_cache
def portal_home(request, token):
    client = _get_client(token)
    appointments = (
        client.appointments.select_related("technician", "equipment")
        .prefetch_related("comments", "purchase_items")
        .order_by("scheduled_start")
    )
    return render(
        request,
        "portal/portal_home.html",
        {
            "client": client,
            "appointments": appointments,
            "comment_form": CommentForm(),
        },
    )


@never_cache
@require_POST
def portal_comment(request, token, pk):
    client = _get_client(token)
    appointment = get_object_or_404(Appointment, pk=pk, client=client)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.appointment = appointment
        comment.author_client = client
        comment.save()
        messages.success(request, "Comentario enviado.")
    else:
        messages.error(request, "El comentario no puede estar vacío.")
    return redirect("portal:home", token=client.access_token)
