"""Platform-level models: tenants (courier companies), subscriptions,
subscription payments and contact messages.

Every business record added in later modules (parcels, riders, ...) must
carry a tenant foreign key that points to Tenant defined here.
"""
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class Tenant(models.Model):
    """One independent courier company using AM Express."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending activation"
        ACTIVE = "active", "Active"
        SUSPENDED = "suspended", "Suspended"

    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_tenants",
    )
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=80, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["status", "name"], name="tenant_status_name_idx")]

    def __str__(self):
        return self.name

    def active_subscription(self):
        """Return the subscription that is currently valid, or None."""
        now = timezone.now()
        return (
            self.subscriptions.filter(expires_at__gt=now, is_active=True)
            .order_by("-expires_at")
            .first()
        )

    def can_operate(self):
        """Tenant may run normal operations only if active AND subscribed."""
        return self.status == self.Status.ACTIVE and self.active_subscription() is not None


class Subscription(models.Model):
    """A monthly AM Express Standard Plan period for a tenant."""

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="subscriptions")
    plan_name = models.CharField(max_length=80, default="AM Express Standard")
    amount_pkr = models.PositiveIntegerField(default=settings.SUBSCRIPTION_PRICE_PKR)
    starts_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-expires_at"]
        indexes = [models.Index(fields=["tenant", "expires_at"], name="sub_tenant_expires_idx")]

    def __str__(self):
        return f"{self.tenant} - {self.plan_name} until {self.expires_at:%Y-%m-%d}"

    def activate(self):
        """Mark the period valid for SUBSCRIPTION_DAYS from its start."""
        self.expires_at = self.starts_at + timedelta(days=settings.SUBSCRIPTION_DAYS)
        self.is_active = True
        self.save(update_fields=["expires_at", "is_active"])

    def is_expired(self):
        return timezone.now() >= self.expires_at


class SubscriptionPayment(models.Model):
    """A payment for a subscription. Only Super Admin can approve bank transfers."""

    class Method(models.TextChoices):
        JAZZCASH = "jazzcash", "JazzCash"
        EASYPAISA = "easypaisa", "EasyPaisa"
        CARD = "card", "Debit/Credit Card"
        BANK_TRANSFER = "bank_transfer", "Bank Transfer"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending verification"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="payments")
    subscription = models.ForeignKey(
        Subscription, on_delete=models.SET_NULL, null=True, blank=True, related_name="payments"
    )
    method = models.CharField(max_length=20, choices=Method.choices)
    amount_pkr = models.PositiveIntegerField(default=settings.SUBSCRIPTION_PRICE_PKR)
    reference = models.CharField(max_length=100, help_text="Transaction / reference id from the customer")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_payments",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["method", "reference"], name="unique_payment_reference_per_method"
            )
        ]

    def __str__(self):
        return f"{self.tenant} - {self.get_method_display()} PKR {self.amount_pkr} ({self.get_status_display()})"


class ContactMessage(models.Model):
    """Messages sent through the public Contact Us form."""

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_handled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.subject} from {self.name}"