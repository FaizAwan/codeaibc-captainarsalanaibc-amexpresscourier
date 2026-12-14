from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.TextChoices):
    SENDER = "sender", "Sender"
    STAFF = "staff", "Courier Staff"
    RIDER = "rider", "Rider"
    RECEIVER = "receiver", "Receiver"
    SUPER_ADMIN = "super_admin", "Super Admin"


class User(AbstractUser):
    """Single user model for every AM Express role.

    Tenant-owned roles (sender, staff, rider, receiver) must have a tenant.
    Super Admin has no tenant and manages the whole platform.
    """

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.SENDER)
    phone = models.CharField(max_length=20, blank=True)
    # Stored as a plain integer id to avoid a circular import with core.Tenant.
    # Enforced as a real foreign key in core/models.py via tenant.owner relations.
    tenant_id = models.PositiveBigIntegerField(null=True, blank=True, db_index=True)

    class Meta:
        verbose_name = "user"
        verbose_name_plural = "users"

    def is_super_admin(self):
        return self.role == Role.SUPER_ADMIN or self.is_superuser

    def dashboard_name(self):
        return {
            Role.SENDER: "sender",
            Role.STAFF: "staff",
            Role.RIDER: "rider",
            Role.RECEIVER: "receiver",
            Role.SUPER_ADMIN: "admin",
        }.get(self.role, "sender")