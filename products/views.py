from django.shortcuts import render, get_object_or_404
from django.core.mail import send_mail
from django.contrib import messages
from django.conf import settings
from django.db import models
from .models import Product, Category
from .forms import ContactForm


def home(request):
    featured_products = Product.objects.filter(is_featured=True)[:6]
    new_arrivals = Product.objects.filter(is_new_arrival=True)[:6]
    categories = Category.objects.filter(parent__isnull=True)
    video_products = Product.objects.exclude(reel_url="").exclude(reel_url__isnull=True) | Product.objects.exclude(video="").exclude(video__isnull=True)
    video_products = video_products.distinct()[:8]

    # Hero slideshow — pulls up to 5 photos from featured/new-arrival products.
    # If no photos exist yet, the template falls back to plain text automatically.
    hero_source = Product.objects.filter(images__isnull=False).distinct().order_by(
        "-is_featured", "-is_new_arrival", "-created_at"
    )[:5]
    hero_images = [p.images.first() for p in hero_source if p.images.exists()]
    hero_css = ""
    count = len(hero_images)
    if count > 1:
        duration = count * 4
        segment = round(100 / count, 2)
        fade_in = round(segment * 0.15, 2)
        hold_end = round(segment * 0.85, 2)
        keyframes = (
            f"@keyframes heroSlideShow {{"
            f"0% {{ opacity: 0; }}"
            f"{fade_in}% {{ opacity: 1; }}"
            f"{hold_end}% {{ opacity: 1; }}"
            f"{segment}% {{ opacity: 0; }}"
            f"100% {{ opacity: 0; }}"
            f"}}"
        )
        delays = "".join(
            f".hero-slide:nth-child({i + 1}) {{ animation: heroSlideShow {duration}s infinite; "
            f"animation-delay: {i * 4}s; }}\n"
            for i in range(count)
        )
        hero_css = keyframes + delays
    elif count == 1:
        hero_css = ".hero-slide { opacity: 1; }"

    context = {
        "featured_products": featured_products,
        "new_arrivals": new_arrivals,
        "categories": categories,
        "video_products": video_products,
        "hero_images": hero_images,
        "hero_css": hero_css,
    }
    return render(request, "products/home.html", context)


def shop_landing(request):
    categories = Category.objects.filter(parent__isnull=True)
    return render(request, "products/shop_landing.html", {"categories": categories})


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)

    if category.subcategories.exists():
        # This is a main category (e.g. Sarees) — show its sub-types as tiles.
        return render(request, "products/category_tiles.html", {
            "category": category,
            "subcategories": category.subcategories.all(),
        })

    # This is a leaf category (e.g. a specific sub-type, or a category with no
    # sub-types at all, like Lehengas) — show the actual products in it.
    products = Product.objects.filter(category=category)
    return render(request, "products/category_products.html", {
        "category": category,
        "products": products,
    })


def shop(request):
    products = Product.objects.all()
    categories = Category.objects.filter(parent__isnull=True).prefetch_related("subcategories")

    category_slug = request.GET.get("category")
    active_parent_slug = None
    if category_slug:
        try:
            selected_category = Category.objects.get(slug=category_slug)
            # If this is a main category, include products from it AND its subcategories.
            # If it's a subcategory itself, just show products directly in it.
            if selected_category.subcategories.exists():
                products = products.filter(
                    models.Q(category=selected_category) | models.Q(category__parent=selected_category)
                )
                active_parent_slug = selected_category.slug
            else:
                products = products.filter(category=selected_category)
                active_parent_slug = selected_category.parent.slug if selected_category.parent else selected_category.slug
        except Category.DoesNotExist:
            products = products.none()

    collection = request.GET.get("collection")
    if collection == "bridal":
        products = products.filter(is_bridal_collection=True)
    elif collection == "new":
        products = products.filter(is_new_arrival=True)

    search_query = request.GET.get("q")
    if search_query:
        products = products.filter(name__icontains=search_query)

    # With a large catalog, never dump every product with no filter applied —
    # show category tiles instead, and only reveal the product grid once the
    # person picks a category, a quick filter, or searches for something.
    has_active_filter = bool(category_slug or collection or search_query)
    if not has_active_filter:
        products = Product.objects.none()

    context = {
        "products": products,
        "categories": categories,
        "active_category": category_slug,
        "active_parent_category": active_parent_slug,
        "search_query": search_query or "",
        "has_active_filter": has_active_filter,
    }
    return render(request, "products/shop.html", context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]

    message_lines = [f"Hi, I'm interested in Product {product.code} ({product.name})."]

    if product.is_on_sale:
        message_lines.append(
            f"I see it's {product.discount_percentage}% off — "
            f"₹{product.price} (was ₹{product.original_price})."
        )
    else:
        message_lines.append(f"Price: ₹{product.price}.")

    primary_image = product.images.first()
    if primary_image:
        photo_url = request.build_absolute_uri(primary_image.image.url)
        message_lines.append(f"Here's the photo: {photo_url}")

    message_lines.append("Please confirm availability and delivery details.")
    whatsapp_message = " ".join(message_lines)

    context = {
        "product": product,
        "related_products": related_products,
        "whatsapp_message": whatsapp_message,
    }
    return render(request, "products/product_detail.html", context)


def about(request):
    return render(request, "products/about.html")


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data["name"]
            email = form.cleaned_data["email"]
            message_body = form.cleaned_data["message"]

            # Sends the enquiry to the boutique owner's email.
            # Requires EMAIL_* settings to be configured in settings.py / .env
            try:
                send_mail(
                    subject=f"New enquiry from {name} - C&R Luxe Designs",
                    message=f"From: {name} ({email})\n\n{message_body}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.BOUTIQUE_OWNER_EMAIL],
                    fail_silently=True,
                )
            except Exception:
                pass

            messages.success(request, "Thank you! Your enquiry has been sent. We'll get back to you shortly.")
            form = ContactForm()
    else:
        form = ContactForm()

    return render(request, "products/contact.html", {"form": form})
