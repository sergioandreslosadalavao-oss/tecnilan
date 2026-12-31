from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (("Tecnilan", {"fields": ("role",)}),)
    add_fieldsets = BaseUserAdmin.add_fieldsets + (("Tecnilan", {"fields": ("role",)}),)
    list_display = ("username", "first_name", "last_name", "email", "role", "is_active")
    list_filter = BaseUserAdmin.list_filter + ("role",)
