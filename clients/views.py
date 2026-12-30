from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import admin_required

from .forms import ClientForm, EquipmentForm
from .models import Client, Equipment, generate_access_token


@admin_required
def client_list(request):
    query = request.GET.get("q", "").strip()
    clients = Client.objects.all()
    if query:
        clients = clients.filter(Q(name__icontains=query) | Q(phone__icontains=query))
    return render(request, "clients/client_list.html", {"clients": clients, "query": query})


@admin_required
def client_detail(request, pk):
    client = get_object_or_404(Client, pk=pk)
    return render(request, "clients/client_detail.html", {"client": client})


@admin_required
def client_create(request):
    form = ClientForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        client = form.save()
        messages.success(request, "Cliente creado correctamente.")
        return redirect("clients:detail", pk=client.pk)
    return render(request, "clients/client_form.html", {"form": form, "title": "Nuevo cliente"})


@admin_required
def client_edit(request, pk):
    client = get_object_or_404(Client, pk=pk)
    form = ClientForm(request.POST or None, instance=client)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Cliente actualizado correctamente.")
        return redirect("clients:detail", pk=client.pk)
    return render(
        request,
        "clients/client_form.html",
        {"form": form, "title": "Editar cliente", "client": client},
    )


@admin_required
def equipment_create(request, client_pk):
    client = get_object_or_404(Client, pk=client_pk)
    form = EquipmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        equipment = form.save(commit=False)
        equipment.client = client
        equipment.save()
        messages.success(request, "Equipo agregado correctamente.")
        return redirect("clients:detail", pk=client.pk)
    return render(
        request,
        "clients/equipment_form.html",
        {"form": form, "client": client, "title": "Agregar equipo"},
    )


@admin_required
def equipment_edit(request, client_pk, equipment_pk):
    client = get_object_or_404(Client, pk=client_pk)
    equipment = get_object_or_404(Equipment, pk=equipment_pk, client=client)
    form = EquipmentForm(request.POST or None, instance=equipment)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Equipo actualizado correctamente.")
        return redirect("clients:detail", pk=client.pk)
    return render(
        request,
        "clients/equipment_form.html",
        {"form": form, "client": client, "equipment": equipment, "title": "Editar equipo"},
    )


@admin_required
@require_POST
def client_deactivate(request, pk):
    client = get_object_or_404(Client, pk=pk)
    client.active = False
    client.save(update_fields=["active", "updated_at"])
    messages.success(request, "Cliente desactivado. Sus equipos e historial se conservaron.")
    return redirect("clients:list")


@admin_required
@require_POST
def client_regenerate_token(request, pk):
    client = get_object_or_404(Client, pk=pk)
    client.access_token = generate_access_token()
    client.save(update_fields=["access_token", "updated_at"])
    messages.success(
        request, "Link del cliente regenerado. El link anterior ya no funciona."
    )
    return redirect("clients:detail", pk=client.pk)
