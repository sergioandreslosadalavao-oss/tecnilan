from django.contrib import admin

from .models import ServiceRequest


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "client", "channel", "status", "preferred_date", "created_at")
    list_filter = ("status", "channel", "created_at")
    search_fields = ("client__name", "client__phone", "problem_description")
    readonly_fields = ("created_at", "updated_at")
