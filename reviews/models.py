from django.conf import settings
from django.db import models
from catalog.models import Product


class Review(models.Model):
    class VerificationLevel(models.TextChoices):
        UNVERIFIED = "unverified", "Unverified"
        CONTACT_VERIFIED = "contact_verified", "Email/Phone Verified"
        PURCHASE_VERIFIED = "purchase_verified", "Purchase Verified"

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(help_text="1 to 5 stars")
    price_paid_bdt = models.PositiveIntegerField(null=True, blank=True)
    verification_level = models.CharField(
        max_length=20,
        choices=VerificationLevel.choices,
        default=VerificationLevel.CONTACT_VERIFIED,
    )
    is_rewarded_campaign = models.BooleanField(default=False)
    would_buy_again = models.BooleanField(default=True)
    after_sales_note = models.CharField(max_length=200, blank=True)
    comment = models.TextField()
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product} - {self.rating}★ ({self.get_verification_level_display()})"