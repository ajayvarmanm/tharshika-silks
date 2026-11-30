
from django.db import models
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from django.urls import reverse
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True, blank=True)
    short_description = models.CharField(max_length=180, blank=True)

    image = models.ImageField(
        upload_to="categories/",
        blank=True,
        null=True
    )

    image_alt_text = models.CharField(
        max_length=180,
        blank=True,
        help_text="Describe the category image for SEO and accessibility."
    )

    is_featured = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class HybridPricingModel(models.Model):

    PRICING_CHOICES = [
        ("starting", "Starting From"),
        ("range", "Price Range"),
        ("enquiry", "Enquiry Only"),
        ("latest", "Check Latest Price"),
    ]

    pricing_type = models.CharField(
        max_length=20,
        choices=PRICING_CHOICES,
        default="enquiry"
    )

    starting_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Required for Starting From and Price Range."
    )

    maximum_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Required only for Price Range."
    )

    price_label = models.CharField(
        max_length=120,
        blank=True,
        help_text="Optional custom pricing label."
    )

    # Legacy fields retained for existing database compatibility.
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    original_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    class Meta:
        abstract = True

    def clean(self):
        super().clean()

        errors = {}

        if self.starting_price is not None and self.starting_price < 0:
            errors["starting_price"] = "Starting price cannot be negative."

        if self.maximum_price is not None and self.maximum_price < 0:
            errors["maximum_price"] = "Maximum price cannot be negative."

        if self.pricing_type == "starting":

            if self.starting_price is None:
                errors["starting_price"] = (
                    "Enter a starting price for this pricing type."
                )

            if self.maximum_price is not None:
                errors["maximum_price"] = (
                    "Maximum price is not required for Starting From."
                )

        elif self.pricing_type == "range":

            if self.starting_price is None:
                errors["starting_price"] = (
                    "Enter the minimum price for the price range."
                )

            if self.maximum_price is None:
                errors["maximum_price"] = (
                    "Enter the maximum price for the price range."
                )

            if (
                self.starting_price is not None
                and self.maximum_price is not None
                and self.maximum_price < self.starting_price
            ):
                errors["maximum_price"] = (
                    "Maximum price must be greater than or equal to starting price."
                )

        elif self.pricing_type in ["enquiry", "latest"]:

            if self.starting_price is not None:
                errors["starting_price"] = (
                    "Price is not required for this pricing type."
                )

            if self.maximum_price is not None:
                errors["maximum_price"] = (
                    "Price is not required for this pricing type."
                )

        if errors:
            raise ValidationError(errors)

    @property
    def pricing_display(self):

        if self.price_label:
            return self.price_label

        if self.pricing_type == "starting" and self.starting_price is not None:
            return f"Starting from ₹{self.starting_price:,.0f}"

        if (
            self.pricing_type == "range"
            and self.starting_price is not None
            and self.maximum_price is not None
        ):
            return (
                f"₹{self.starting_price:,.0f} – "
                f"₹{self.maximum_price:,.0f}"
            )

        if self.pricing_type == "latest":
            return "Check Latest Price"

        return "Enquire for Price"


class Product(HybridPricingModel):

    FABRIC_CHOICES = [
        ("pure-silk", "Pure Silk"),
        ("soft-silk", "Soft Silk"),
        ("cotton", "Cotton"),
        ("mercerised-cotton", "Pure Mercerised Cotton"),
        ("linen", "Linen"),
        ("blend", "Blend"),
    ]

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products"
    )

    name = models.CharField(max_length=180)
    slug = models.SlugField(unique=True, blank=True)

    fabric_type = models.CharField(
        max_length=40,
        choices=FABRIC_CHOICES,
        default="cotton"
    )

    description = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True
    )

    stock_quantity = models.PositiveIntegerField(
        default=0,
        help_text="Available product quantity in stock."
    )

    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_featured", "-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse(
            "store:product_detail",
            kwargs={"slug": self.slug}
        )

    @property
    def discount_percent(self):
        if (
            self.original_price
            and self.price
            and self.original_price > self.price
        ):
            return round(
                (1 - self.price / self.original_price) * 100
            )

        return 0

    @property
    def is_in_stock(self):
        return self.stock_quantity > 0

    def __str__(self):
        return self.name


# ==========================================
# OFFERS & PROMOTIONS
# ==========================================

class Offer(models.Model):

    DISCOUNT_CHOICES = [
        ("none", "Promotional Banner Only"),
        ("percentage", "Percentage Discount (%)"),
        ("fixed", "Fixed Amount Discount (₹)"),
    ]

    title = models.CharField(max_length=180)
    subtitle = models.CharField(max_length=240, blank=True)
    description = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="offers/",
        blank=True,
        null=True
    )

    discount_type = models.CharField(
        max_length=20,
        choices=DISCOUNT_CHOICES,
        default="none"
    )

    discount_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Enter percentage or fixed discount amount."
    )

    start_date = models.DateField(
        blank=True,
        null=True
    )

    valid_until = models.DateField(
        blank=True,
        null=True,
        verbose_name="End Date"
    )

    products = models.ManyToManyField(
        Product,
        blank=True,
        related_name="offers"
    )

    categories = models.ManyToManyField(
        Category,
        blank=True,
        related_name="offers"
    )

    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "-id"]

    def clean(self):
        super().clean()

        errors = {}

        if self.discount_type == "none":

            if self.discount_value is not None:
                errors["discount_value"] = (
                    "Discount value is not required for banner-only offers."
                )

        else:

            if self.discount_value is None:
                errors["discount_value"] = "Enter a discount value."

            elif self.discount_value <= 0:
                errors["discount_value"] = (
                    "Discount value must be greater than zero."
                )

            elif (
                self.discount_type == "percentage"
                and self.discount_value > 100
            ):
                errors["discount_value"] = (
                    "Percentage discount cannot exceed 100%."
                )

        if (
            self.start_date
            and self.valid_until
            and self.valid_until < self.start_date
        ):
            errors["valid_until"] = (
                "End date must be on or after the start date."
            )

        if errors:
            raise ValidationError(errors)

    @property
    def is_expired(self):
        return bool(
            self.valid_until
            and self.valid_until < timezone.localdate()
        )

    @property
    def is_current(self):

        today = timezone.localdate()

        return (
            self.is_active
            and not self.is_expired
            and (
                self.start_date is None
                or self.start_date <= today
            )
            and (
                self.valid_until is None
                or self.valid_until >= today
            )
        )

    def __str__(self):
        return self.title


# ==========================================
# PILGRIM COMBOS
# ==========================================

class PilgrimCombo(HybridPricingModel):

    name = models.CharField(max_length=180)

    description = models.CharField(
        max_length=240,
        blank=True
    )

    items = models.TextField(
        help_text="Enter one item per line."
    )

    image = models.ImageField(
        upload_to="combos/",
        blank=True,
        null=True
    )

    # Optional combo category for grouping packages.
    combo_type = models.CharField(
        max_length=100,
        blank=True,
        help_text="Example: Temple Visit, Pilgrimage Essentials, Travel Kit."
    )

    # Optional quantity / package information.
    package_quantity = models.PositiveIntegerField(
        default=1,
        help_text="Number of packages available or included."
    )

    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


# ==========================================
# TESTIMONIALS
# ==========================================


class Testimonial(models.Model):

    customer_name = models.CharField(max_length=120)

    location = models.CharField(
        max_length=120,
        blank=True
    )

    review = models.TextField()

    customer_image = models.ImageField(
        upload_to="testimonials/",
        blank=True,
        null=True
    )

    rating = models.PositiveSmallIntegerField(
        default=5,
        choices=[
            (1, "1 Star"),
            (2, "2 Stars"),
            (3, "3 Stars"),
            (4, "4 Stars"),
            (5, "5 Stars"),
        ]
    )

    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "-id"]

    def __str__(self):
        return self.customer_name


# ==========================================
# STORE SETTINGS
# ==========================================

class StoreSettings(models.Model):

    store_name = models.CharField(
        max_length=160,
        default="Tharshika Silks"
    )

    tamil_name = models.CharField(
        max_length=160,
        default="தர்ஷிகா சில்க்ஸ்"
    )

    tagline = models.CharField(
        max_length=240,
        default="Tradition Woven Beautifully."
    )
    description = models.TextField(
    blank=True,
    help_text="Short description about Tharshika Silks"
)

    email = models.EmailField(blank=True)

    phone = models.CharField(max_length=40, blank=True)
    whatsapp_number = models.CharField(max_length=40, blank=True)

    address = models.TextField(
        default="Uchipuli, Ramanathapuram, Tamil Nadu"
    )

    opening_hours = models.CharField(
        max_length=120,
        default="7:00 AM – 10:00 PM · Open Daily"
    )

    maps_embed_url = models.URLField(max_length=250, blank=True)
    maps_direction_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)

    logo = models.ImageField(
        upload_to="store/",
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = "Store Settings"
        verbose_name_plural = "Store Settings"

    def __str__(self):
        return self.store_name

class GalleryBanner(models.Model):

    CONTENT_TYPE_CHOICES = [
        ("banner", "Homepage Banner"),
        ("gallery", "Gallery Image"),
    ]

    content_type = models.CharField(
        max_length=20,
        choices=CONTENT_TYPE_CHOICES,
        default="gallery"
    )

    title = models.CharField(
        max_length=180,
        blank=True
    )

    description = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="gallery_banners/"
    )

    mobile_image = models.ImageField(
        upload_to="gallery_banners/mobile/",
        blank=True,
        null=True
    )

    alt_text = models.CharField(
        max_length=180,
        blank=True
    )

    button_text = models.CharField(
        max_length=80,
        blank=True
    )

    button_url = models.URLField(
        max_length=500,
        blank=True
    )

    sort_order = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]
        verbose_name = "Gallery / Banner"
        verbose_name_plural = "Gallery & Banners"

    def __str__(self):
        return self.title or self.get_content_type_display()
