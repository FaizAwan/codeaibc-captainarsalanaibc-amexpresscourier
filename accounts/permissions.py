"""Role-based access helpers used by page views and JSON APIs."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect

from accounts.models import Role


def role_required(*allowed_roles):
    """Allow only logged-in users whose role is in allowed_roles.

    Super Admin always passes. Other users are redirected to their own
    dashboard instead of seeing a forbidden page.
    """

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            user = request.user
            if user.is_super_admin() or user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            return redirect("accounts:dashboard_redirect")

        return wrapper

    return decorator


def api_role_required(*allowed_roles):
    """JSON version of role_required: returns 401/403 instead of redirecting."""

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                return JsonResponse({"ok": False, "error": "Login required."}, status=401)
            if user.is_super_admin() or user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            return JsonResponse({"ok": False, "error": "Permission denied."}, status=403)

        return wrapper

    return decorator


def tenant_of(user):
    """Return the tenant id the user belongs to (None for Super Admin)."""
    if user.is_super_admin():
        return None
    return user.tenant_id


__all__ = ["Role", "role_required", "api_role_required", "tenant_of"]