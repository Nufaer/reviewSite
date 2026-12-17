from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from catalog.models import Brand, Category, PriceRecord, Product
from reviews.models import Review


class Command(BaseCommand):
    help = "Seed sample Bangladesh smartphone data and reviews for the platform demo"

    def handle(self, *args, **options):
        User = get_user_model()
        reviewer, _ = User.objects.get_or_create(
            username="dhaka_buyer1",
            defaults={"email": "buyer1@example.com", "phone_verified": True, "email_verified": True},
        )
        reviewer.set_password("DemoPass123!")
        reviewer.save()

        phones_cat, _ = Category.objects.get_or_create(name="Smartphones", slug="smartphones")

        items = [
            {
                "brand": ("Samsung", "samsung", True),
                "slug": "samsung-galaxy-a07-6-128",
                "name": "Galaxy A07",
                "aliases": "galaxy a07, samsung a07",
                "battery_mah": 5000,
                "ram_gb": 6,
                "storage_gb": 128,
                "has_5g": False,
                "is_sponsored": False,
                "price": 17499,
                "seller": "Samsung Official Store BD",
                "ratings": [(5, Review.VerificationLevel.PURCHASE_VERIFIED, "Good service network in Dhaka"),
                             (4, Review.VerificationLevel.CONTACT_VERIFIED, "Steady daily performance")],
            },
            {
                "brand": ("TECNO", "tecno", True),
                "slug": "tecno-spark-40-5g-8-128",
                "name": "Spark 40 5G",
                "aliases": "tecno spark 40, spark 40 5g",
                "battery_mah": 6000,
                "ram_gb": 8,
                "storage_gb": 128,
                "has_5g": True,
                "is_sponsored": False,
                "price": 16999,
                "seller": "Gadget & Gear",
                "ratings": [(5, Review.VerificationLevel.PURCHASE_VERIFIED, "Big 6000mAh battery lasts over a day"),
                             (5, Review.VerificationLevel.PURCHASE_VERIFIED, "Smooth 120Hz screen for the price")],
            },
            {
                "brand": ("Xiaomi", "xiaomi", False),
                "slug": "xiaomi-redmi-note-15-8-256",
                "name": "Redmi Note 15",
                "aliases": "redmi note 15, note 15",
                "battery_mah": 5500,
                "ram_gb": 8,
                "storage_gb": 256,
                "has_5g": True,
                "is_sponsored": True,
                "price": 27999,
                "seller": "Pickaboo",
                "ratings": [(3, Review.VerificationLevel.CONTACT_VERIFIED, "Solid display, average low-light camera")],
            },
        ]

        for entry in items:
            b_name, b_slug, b_ver = entry["brand"]
            brand, _ = Brand.objects.get_or_create(name=b_name, slug=b_slug, defaults={"is_verified": b_ver})
            product, _ = Product.objects.get_or_create(
                slug=entry["slug"],
                defaults={
                    "category": phones_cat,
                    "brand": brand,
                    "name": entry["name"],
                    "banglish_aliases": entry["aliases"],
                    "battery_mah": entry["battery_mah"],
                    "ram_gb": entry["ram_gb"],
                    "storage_gb": entry["storage_gb"],
                    "has_5g": entry["has_5g"],
                    "is_sponsored": entry["is_sponsored"],
                },
            )
            if not product.price_records.exists():
                PriceRecord.objects.create(
                    product=product,
                    price_bdt=entry["price"],
                    seller_name=entry["seller"],
                )
            if not product.reviews.exists():
                for stars, ver_level, note in entry["ratings"]:
                    Review.objects.create(
                        product=product,
                        author=reviewer,
                        rating=stars,
                        price_paid_bdt=entry["price"],
                        verification_level=ver_level,
                        after_sales_note=note,
                        comment=note,
                        is_approved=True,
                    )

        self.stdout.write(self.style.SUCCESS("Seeded smartphone demo data successfully."))