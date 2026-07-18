from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, help_text="Used in the URL, e.g. 'sarees' or 'kanchi-cotton'")
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subcategories",
        help_text="Leave blank for a main category (e.g. Sarees). "
                   "Select a parent to make this a sub-type within it (e.g. Kanchi Cotton, within Sarees).",
    )
    image = models.ImageField(
        upload_to="categories/",
        blank=True,
        null=True,
        help_text="Optional. A representative photo shown as the background of this category's tile "
                   "(e.g. a nice shot of a saree from this category). If left blank, a plain color background is used instead.",
    )

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["parent__name", "name"]

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} — {self.name}"
        return self.name

    @property
    def total_product_count(self):
        """Count of products directly in this category, plus any in its subcategories."""
        count = self.products.count()
        for sub in self.subcategories.all():
            count += sub.products.count()
        return count

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["parent__name", "name"]

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} — {self.name}"
        return self.name

    @property
    def total_product_count(self):
        """Count of products directly in this category, plus any in its subcategories."""
        count = self.products.count()
        for sub in self.subcategories.all():
            count += sub.products.count()
        return count


class Product(models.Model):
    STOCK_CHOICES = [
        ("in_stock", "In Stock"),
        ("made_to_order", "Made to Order"),
        ("sold_out", "Sold Out"),
    ]

    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True, help_text="e.g. CRL-SAR-1025")
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="products")
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text="The current selling price.")
    original_price = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True,
        help_text="Optional. Set this to the price before a discount (e.g. 10000) if this piece is on sale. "
                   "Leave blank if there's no discount. Must be higher than Price to show a discount.",
    )
    fabric = models.CharField(max_length=100, blank=True)
    color = models.CharField(max_length=100, blank=True)
    size = models.CharField(max_length=100, blank=True, help_text="e.g. Free size / S,M,L / Custom")
    blouse_details = models.CharField(max_length=200, blank=True, help_text="Only relevant for sarees")
    stock_status = models.CharField(max_length=20, choices=STOCK_CHOICES, default="in_stock")
    stock_quantity = models.PositiveIntegerField(
        default=1,
        help_text="How many of this exact piece (same design and colour) you currently have. "
                   "Reduce this by 1 whenever one sells — through the website, WhatsApp, Instagram, or in person. "
                   "When it reaches 0, the site automatically marks this piece as 'Sold Out'.",
    )
    is_new_arrival = models.BooleanField(default=False)
    is_bridal_collection = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    reel_url = models.URLField(
        blank=True,
        help_text="Paste the full Instagram Reel link (e.g. https://www.instagram.com/reel/ABC123/). Leave blank if none.",
    )
    video = models.FileField(
        upload_to="product_videos/",
        blank=True,
        null=True,
        help_text="Upload a raw video file directly (MP4 recommended). Leave blank if you're using a Reel link instead.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def save(self, *args, **kwargs):
        # Auto-flip to Sold Out once quantity hits 0 (only for in-stock items —
        # "Made to Order" pieces aren't tied to a physical count).
        if self.stock_status == "in_stock" and self.stock_quantity <= 0:
            self.stock_status = "sold_out"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("product_detail", kwargs={"slug": self.slug})

    @property
    def whatsapp_message(self):
        return f"Hi, I'm interested in Product {self.code} ({self.name}). Please confirm availability and delivery details."

    @property
    def has_video_content(self):
        return bool(self.reel_url or self.video)

    @property
    def is_on_sale(self):
        return bool(self.original_price and self.original_price > self.price)

    @property
    def discount_percentage(self):
        if not self.is_on_sale:
            return None
        return round((1 - (self.price / self.original_price)) * 100)


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/")
    alt_text = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_primary", "id"]

    def __str__(self):
        return f"Image for {self.product.name}"
