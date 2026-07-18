from django.core.management.base import BaseCommand
from products.models import Category, Product


class Command(BaseCommand):
    help = "Loads sample categories and products so you can see the site with real content."

    def handle(self, *args, **options):
        sarees, _ = Category.objects.get_or_create(name="Sarees", slug="sarees")
        lehengas, _ = Category.objects.get_or_create(name="Lehengas", slug="lehengas")
        accessories, _ = Category.objects.get_or_create(name="Accessories", slug="accessories")

        sample_products = [
            dict(name="Emerald Silk Saree", code="CRL-SAR-1001", slug="emerald-silk-saree",
                 category=sarees, price=8500, fabric="Pure Silk", color="Emerald Green",
                 size="Free Size", blouse_details="Unstitched blouse piece included",
                 stock_status="in_stock", is_new_arrival=True, is_featured=True,
                 description="A rich emerald silk saree with hand-finished gold zari border, perfect for festive occasions."),
            dict(name="Ivory Bridal Lehenga", code="CRL-LEH-2003", slug="ivory-bridal-lehenga",
                 category=lehengas, price=32000, fabric="Velvet & Net", color="Ivory & Gold",
                 size="Custom Stitching Available", blouse_details="",
                 stock_status="made_to_order", is_bridal_collection=True, is_featured=True,
                 description="Hand-embroidered bridal lehenga with intricate zardozi work, made to order for your special day."),
            dict(name="Wine Chanderi Saree", code="CRL-SAR-1015", slug="wine-chanderi-saree",
                 category=sarees, price=6200, fabric="Chanderi Cotton", color="Wine",
                 size="Free Size", blouse_details="Matching blouse piece included",
                 stock_status="in_stock", is_new_arrival=True,
                 description="Lightweight Chanderi saree with a subtle sheen, ideal for daytime celebrations."),
            dict(name="Gold Thread Clutch", code="CRL-ACC-3002", slug="gold-thread-clutch",
                 category=accessories, price=1800, fabric="Silk Brocade", color="Gold",
                 size="One Size", stock_status="in_stock",
                 description="A hand-finished clutch with gold thread embroidery, the perfect finishing touch."),
        ]

        for data in sample_products:
            Product.objects.get_or_create(code=data["code"], defaults=data)

        self.stdout.write(self.style.SUCCESS(f"Loaded {len(sample_products)} sample products across 3 categories."))
