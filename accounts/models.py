from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    phone_verified = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)


class BrandMember(models.Model):
    class Role(models.TextChoices):
        EDITOR = "brand_editor", "Brand Editor"
        MANAGER = "brand_manager", "Brand Manager"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    brand = models.ForeignKey("catalog.Brand", on_delete=models.CASCADE, related_name="members")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.EDITOR)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("user", "brand")

    def __str__(self):
        return f"{self.user} - {self.brand} ({self.role})"


class AuditLog(models.Model):
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    action = models.CharField(max_length=120)
    target_type = models.CharField(max_length=60)
    target_id = models.CharField(max_length=60)
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.created_at:%Y-%m-%d}] {self.action} ({self.target_type}:{self.target_id})"