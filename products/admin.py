from django.contrib import admin
from .models import Category, Product, ProductImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
     list_display = ["name", "parent", "slug", "image"]
     list_filter = ["parent"]
     prepopulated_fields = {"slug": ("name",)}


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "category", "price", "original_price", "discount_display", "stock_quantity", "stock_status", "is_new_arrival", "is_featured", "video_content_display"]
    list_editable = ["stock_quantity"]
    list_filter = ["category", "stock_status", "is_new_arrival", "is_bridal_collection", "is_featured"]
    search_fields = ["name", "code", "description"]
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductImageInline]
    fieldsets = (
        (None, {
            "fields": ("name", "code", "slug", "category", "description")
        }),
        ("Pricing & Details", {
            "fields": ("price", "original_price", "fabric", "color", "size", "blouse_details", "stock_status", "stock_quantity"),
            "description": "To put a piece on sale, set 'Original price' higher than 'Price' — "
                           "the discount percentage and strikethrough price will show automatically on the site."
        }),
        ("Homepage Highlights", {
            "fields": ("is_new_arrival", "is_bridal_collection", "is_featured")
        }),
        ("Video / Reel (optional)", {
            "fields": ("reel_url", "video"),
            "description": "Add an Instagram Reel link, upload a video file directly, or both. "
                           "Products with either will appear in the 'Watch and Shop' section on your homepage."
        }),
    )

    @admin.display(boolean=True, description="Has Video")
    def video_content_display(self, obj):
        return obj.has_video_content

    @admin.display(description="Discount")
    def discount_display(self, obj):
        return f"{obj.discount_percentage}% off" if obj.is_on_sale else "—"
