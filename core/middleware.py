"""Blocks normal business pages for tenants without a valid subscription.

Expired or unpaid tenants can still reach login, logout, subscription,
renewal, payment and public pages.
"""
from django.shortcuts import redirect
from django.urls import reverse

ALLOWED_PREFIXES = (
    "/static/",
    "/admin/",
    "/accounts/",
    "/subscription",
    "/payment",
    "/contact",
    "/about",
    "/features",
    "/services",
    "/pricing",
    "/track",
    "/api/public/",
)
PUBLIC_PATHS = {"/"}


class SubscriptionGateMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if path in PUBLIC_PATHS or path.startswith(ALLOWED_PREFIXES):
            return self.get_response(request)

        user = request.user
        if user.is_authenticated and not user.is_super_admin() and user.tenant_id:
            from core.models import Tenant

            tenant = Tenant.objects.filter(pk=user.tenant_id).first()
            if tenant is not None and not tenant.can_operate():
                return redirect(reverse("core:subscription"))

        return self.get_response(request)