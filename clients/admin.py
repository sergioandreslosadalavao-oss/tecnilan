from django.contrib import admin

from .models import Client, Equipment


class EquipmentInline(admin.TabularInline):
    model = Equipment
    extra = 0


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email", "city", "preferred_channel", "active")
    search_fields = ("name", "phone", "email")
    list_filter = ("active", "preferred_channel")
    readonly_fields = ("access_token", "created_at", "updated_at")
    inlines = [EquipmentInline]


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ("appliance_type", "brand", "model", "serial_number", "client")
    search_fields = (
        "appliance_type",
        "brand",
        "model",
        "serial_number",
        "client__name",
    )
