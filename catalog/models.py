from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name


class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products")
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name="products")
    name = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    banglish_aliases = models.CharField(
        max_length=255,
        blank=True,
        help_text="Comma-separated Banglish/alt spellings, e.g., redmi note 15, galaxy a07",
    )
    battery_mah = models.PositiveIntegerField(default=5000)
    ram_gb = models.PositiveIntegerField(default=4)
    storage_gb = models.PositiveIntegerField(default=128)
    has_5g = models.BooleanField(default=False)
    is_sponsored = models.BooleanField(
        default=False,
        help_text="Paid promotions are labeled and never alter scores or verdicts.",
    )

    def __str__(self):
        return f"{self.brand.name} {self.name} ({self.ram_gb}/{self.storage_gb}GB)"


class PriceRecord(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="price_records")
    price_bdt = models.PositiveIntegerField()
    seller_name = models.CharField(max_length=120)
    source_url = models.URLField(blank=True)
    checked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-checked_at"]

    def __str__(self):
        return f"{self.product} - ৳{self.price_bdt:,} ({self.seller_name})"