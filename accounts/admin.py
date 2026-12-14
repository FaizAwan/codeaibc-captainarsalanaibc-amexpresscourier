from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from accounts.models import User


@admin.register(User)
class AMUserAdmin(UserAdmin):
    list_display = ("email", "username", "role", "tenant_id", "is_active", "is_staff")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("email", "username", "first_name", "last_name", "phone")
    fieldsets = UserAdmin.fieldsets + (
        ("AM Express", {"fields": ("role", "phone", "tenant_id")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("AM Express", {"fields": ("role", "phone", "tenant_id", "email")}),
    )