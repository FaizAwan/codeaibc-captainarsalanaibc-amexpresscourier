from datetime import timedelta

from django.contrib import messages
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import Role, User
from accounts.permissions import role_required
from core.forms import ContactForm, SubscriptionPaymentForm
from core.models import ContactMessage, Subscription, SubscriptionPayment, Tenant


def home(request):
    return render(request, "core/home.html")


def about(request):
    return render(request, "core/about.html")


def features(request):
    return render(request, "core/features.html")


def services(request):
    return render(request, "core/services.html")


def pricing(request):
    return render(request, "core/pricing.html")


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you! Our team will contact you shortly.")
            return redirect("core:contact")
    else:
        form = ContactForm()
    return render(request, "core/contact.html", {"form": form})


@role_required(Role.SENDER, Role.STAFF, Role.RIDER, Role.RECEIVER)
def subscription(request):
    """Tenant owners view their plan and submit a payment for renewal."""
    tenant = Tenant.objects.filter(owner=request.user).first()
    if request.method == "POST" and tenant is not None:
        form = SubscriptionPaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.tenant = tenant
            payment.save()
            messages.success(
                request,
                "Payment submitted. Bank transfers are approved by AM Express Super Admin.",
            )
            return redirect("core:subscription")
    else:
        form = SubscriptionPaymentForm()
    context = {
        "tenant": tenant,
        "form": form,
        "active_subscription": tenant.active_subscription() if tenant else None,
        "payments": tenant.payments.all()[:20] if tenant else [],
    }
    return render(request, "core/subscription.html", context)


@role_required()
def admin_dashboard(request):
    """Platform-wide view for Super Admin only (role_required with no roles
    lets only Super Admin pass, because it is checked by is_super_admin())."""
    today = timezone.now()
    month_start = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    context = {
        "tenant_count": Tenant.objects.count(),
        "active_tenants": Tenant.objects.filter(status=Tenant.Status.ACTIVE).count(),
        "user_count": User.objects.count(),
        "pending_payments": SubscriptionPayment.objects.filter(
            status=SubscriptionPayment.Status.PENDING
        ).select_related("tenant")[:50],
        "approved_revenue": SubscriptionPayment.objects.filter(
            status=SubscriptionPayment.Status.APPROVED, reviewed_at__gte=month_start
        ).aggregate(total=Sum("amount_pkr"))["total"]
        or 0,
        "total_revenue": SubscriptionPayment.objects.filter(
            status=SubscriptionPayment.Status.APPROVED
        ).aggregate(total=Sum("amount_pkr"))["total"]
        or 0,
        "tenants": Tenant.objects.annotate(payment_count=Count("payments")).order_by("name")[:100],
        "messages": ContactMessage.objects.filter(is_handled=False)[:50],
        "expiring_soon": Subscription.objects.filter(
            is_active=True, expires_at__lte=today + timedelta(days=5), expires_at__gt=today
        ).select_related("tenant")[:50],
    }
    return render(request, "core/admin_dashboard.html", context)


@require_POST
@role_required()
def approve_payment(request, pk):
    """Super Admin approves a bank transfer and activates the subscription."""
    payment = get_object_or_404(SubscriptionPayment, pk=pk)
    if payment.status != SubscriptionPayment.Status.PENDING:
        messages.error(request, "This payment has already been reviewed.")
        return redirect("core:admin_dashboard")

    tenant = payment.tenant
    now = timezone.now()
    current = tenant.active_subscription()
    starts_at = current.expires_at if current else now
    subscription_obj = Subscription.objects.create(
        tenant=tenant,
        amount_pkr=payment.amount_pkr,
        starts_at=starts_at,
        expires_at=starts_at + timedelta(days=30),
        is_active=True,
    )
    payment.subscription = subscription_obj
    payment.status = SubscriptionPayment.Status.APPROVED
    payment.reviewed_by = request.user
    payment.reviewed_at = now
    payment.save()

    tenant.status = Tenant.Status.ACTIVE
    tenant.save(update_fields=["status", "updated_at"])
    messages.success(request, f"Payment approved. {tenant.name} is active.")
    return redirect("core:admin_dashboard")


@require_POST
@role_required()
def reject_payment(request, pk):
    payment = get_object_or_404(SubscriptionPayment, pk=pk)
    if payment.status == SubscriptionPayment.Status.PENDING:
        payment.status = SubscriptionPayment.Status.REJECTED
        payment.reviewed_by = request.user
        payment.reviewed_at = timezone.now()
        payment.save()
        messages.info(request, "Payment rejected.")
    return redirect("core:admin_dashboard")


@require_POST
@role_required()
def toggle_tenant(request, pk):
    """Suspend or reactivate a tenant account."""
    tenant = get_object_or_404(Tenant, pk=pk)
    if tenant.status == Tenant.Status.SUSPENDED:
        tenant.status = Tenant.Status.ACTIVE
        messages.success(request, f"{tenant.name} reactivated.")
    else:
        tenant.status = Tenant.Status.SUSPENDED
        messages.info(request, f"{tenant.name} suspended.")
    tenant.save(update_fields=["status", "updated_at"])
    return redirect("core:admin_dashboard")