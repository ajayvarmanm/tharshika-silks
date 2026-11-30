from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from .models import (
    Category,
    Offer,
    PilgrimCombo,
    Product,
    StoreSettings,
    Testimonial,
    GalleryBanner,
)


def _settings():
    return StoreSettings.objects.first()


def home(request):
    context = {
        "store": _settings(),
        "categories": Category.objects.filter(is_featured=True)[:4],
        "featured_products": Product.objects.filter(
            is_active=True,
            is_featured=True
        )[:6],
        "offers": Offer.objects.filter(is_active=True)[:3],
        "combos": PilgrimCombo.objects.filter(is_active=True)[:3],
        "testimonials": Testimonial.objects.filter(
            is_active=True
        )[:20],

        "gallery_preview": GalleryBanner.objects.filter(
            content_type="gallery",
            is_active=True
        ).order_by("sort_order", "-created_at")[:6],
    }

    return render(request, "store/home.html", context)

def gallery(request):
    images = GalleryBanner.objects.filter(
        content_type="gallery",
        is_active=True
    ).order_by("sort_order", "-created_at")

    return render(request, "store/gallery.html", {
        "store": _settings(),
        "gallery_images": images,
    })
def collections(request):
    products = Product.objects.filter(is_active=True)
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    fabric = request.GET.get("fabric", "").strip()
    sort = request.GET.get("sort", "newest")

    if q:
        products = products.filter(
            Q(name__icontains=q) |
            Q(description__icontains=q) |
            Q(fabric_type__icontains=q)
        )
    if category:
        products = products.filter(category__slug=category)
    if fabric:
        products = products.filter(fabric_type=fabric)

    sort_map = {
        "price-low": "price",
        "price-high": "-price",
        "name": "name",
        "newest": "-created_at",
    }
    products = products.order_by(sort_map.get(sort, "-created_at"))

    context = {
        "store": _settings(),
        "products": products,
        "categories": Category.objects.all(),
        "selected_category": category,
        "selected_fabric": fabric,
        "selected_sort": sort,
        "query": q,
    }
    return render(request, "store/collections.html", context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    similar = Product.objects.filter(
        category=product.category, is_active=True
    ).exclude(pk=product.pk)[:4]
    return render(request, "store/product_detail.html", {
        "store": _settings(),
        "product": product,
        "similar_products": similar,
    })



def offers(request):
    active_offers = Offer.objects.filter(is_active=True)

    # Only the latest 5 active offers with uploaded images
    hero_offers = active_offers.filter(
        image__isnull=False
    ).exclude(
        image=""
    ).order_by("-id")[:5]

    return render(request, "store/offers.html", {
        "store": _settings(),
        "offers": active_offers,
        "hero_offers": hero_offers,
        "combos": PilgrimCombo.objects.filter(is_active=True),
    })



def contact(request):
    return render(request, "store/contact.html", {"store": _settings()})
