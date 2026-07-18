from django.core.management.base import BaseCommand
from products.models import Category


class Command(BaseCommand):
    help = "Sets up saree sub-type categories (Kanchipuram, Banarasi, etc.) and the Onam Collections category."

    def handle(self, *args, **options):
        sarees, _ = Category.objects.get_or_create(name="Sarees", slug="sarees")

        saree_subtypes = [
            ("Kanchipuram Semi Silk Sarees", "kanchipuram-semi-silk-sarees"),
            ("Banarasi Sarees", "banarasi-sarees"),
            ("Semi Silk Sarees", "semi-silk-sarees"),
            ("Kanchipuram Pure Silk Sarees", "kanchipuram-pure-silk-sarees"),
            ("Designer Sarees", "designer-sarees"),
            ("Tissue Silk Sarees", "tissue-silk-sarees"),
        ]

        for name, slug in saree_subtypes:
            Category.objects.get_or_create(slug=slug, defaults={"name": name, "parent": sarees})

        # Onam Collections stands on its own as a separate top-level category.
        Category.objects.get_or_create(slug="onam-collections", defaults={"name": "Onam Collections"})

        self.stdout.write(self.style.SUCCESS(
            f"Created {len(saree_subtypes)} saree sub-categories under 'Sarees', "
            f"plus 'Onam Collections' as a top-level category."
        ))
