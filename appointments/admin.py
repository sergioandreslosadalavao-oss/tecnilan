from django.contrib import admin

from .models import AgendaConfig, Appointment, Comment, OpeningHours, PurchaseItem


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0


class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 0


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "client",
        "technician",
        "scheduled_start",
        "status",
        "estimated_duration_minutes",
    )
    list_filter = ("status", "technician", "scheduled_start")
    search_fields = ("client__name", "client__phone")
    readonly_fields = ("created_at", "updated_at")
    inlines = [CommentInline, PurchaseItemInline]


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "appointment", "author_user", "author_client", "created_at")


@admin.register(PurchaseItem)
class PurchaseItemAdmin(admin.ModelAdmin):
    list_display = ("id", "appointment", "description", "quantity", "created_by")


@admin.register(OpeningHours)
class OpeningHoursAdmin(admin.ModelAdmin):
    list_display = ("weekday", "opens_at", "closes_at")
    list_filter = ("weekday",)
    ordering = ("weekday", "opens_at")


@admin.register(AgendaConfig)
class AgendaConfigAdmin(admin.ModelAdmin):
    list_display = ("default_duration_minutes", "buffer_minutes")

    def has_add_permission(self, request):
        return not AgendaConfig.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
