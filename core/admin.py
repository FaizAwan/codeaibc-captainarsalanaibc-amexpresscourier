from django.contrib import admin

from core.models import ContactMessage, Subscription, SubscriptionPayment, Tenant


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "owner", "status", "city", "created_at")
    list_filter = ("status", "city")
    search_fields = ("name", "slug", "email", "phone")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("tenant", "plan_name", "amount_pkr", "starts_at", "expires_at", "is_active")
    list_filter = ("is_active", "plan_name")
    search_fields = ("tenant__name",)


@admin.register(SubscriptionPayment)
class SubscriptionPaymentAdmin(admin.ModelAdmin):
    list_display = ("tenant", "method", "amount_pkr", "reference", "status", "created_at")
    list_filter = ("status", "method")
    search_fields = ("tenant__name", "reference")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "name", "email", "is_handled", "created_at")
    list_filter = ("is_handled",)
    search_fields = ("name", "email", "subject")