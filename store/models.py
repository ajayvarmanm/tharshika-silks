
from django.db import models
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True, blank=True)
    short_description = models.CharField(max_length=180, blank=True)
    image = models.ImageField(upload_to="categories/", blank=True, null=True)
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
        default="enquiry",
    )

    starting_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Required for Starting From and Price Range.",
    )

    maximum_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Required only for Price Range.",
    )

    price_label = models.CharField(
        max_length=120,
        blank=True,
        help_text="Optional custom pricing label.",
    )

    # Legacy fields retained temporarily for existing database compatibility.
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )

    original_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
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
                    "Maximum price is not required for this pricing type."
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
        related_name="products",
    )

    name = models.CharField(max_length=180)
    slug = models.SlugField(unique=True, blank=True)

    fabric_type = models.CharField(
        max_length=40,
        choices=FABRIC_CHOICES,
        default="cotton",
    )

    description = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True,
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
            kwargs={"slug": self.slug},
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

    def __str__(self):
        return self.name


class Offer(models.Model):
    title = models.CharField(max_length=180)
    subtitle = models.CharField(max_length=240, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="offers/", blank=True, null=True)
    valid_until = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "-id"]

    def __str__(self):
        return self.title


class PilgrimCombo(HybridPricingModel):
    name = models.CharField(max_length=180)
    description = models.CharField(max_length=240, blank=True)
    items = models.TextField(help_text="One item per line")
    image = models.ImageField(upload_to="combos/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class Testimonial(models.Model):
    customer_name = models.CharField(max_length=120)
    location = models.CharField(max_length=120, blank=True)
    review = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "-id"]

    def __str__(self):
        return self.customer_name


class StoreSettings(models.Model):
    store_name = models.CharField(max_length=160, default="Tharshika Silks")
    tamil_name = models.CharField(max_length=160, default="தர்ஷிகா சில்க்ஸ்")
    tagline = models.CharField(max_length=240, default="Tradition Woven Beautifully.")
    phone = models.CharField(max_length=40, blank=True)
    whatsapp_number = models.CharField(max_length=40, blank=True)
    address = models.TextField(
        default="Uchipuli, Ramanathapuram, Tamil Nadu"
    )
    opening_hours = models.CharField(
        max_length=120,
        default="7:00 AM – 10:00 PM · Open Daily",
    )
    maps_embed_url = models.URLField(max_length=250, blank=True)
    maps_direction_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)

    class Meta:
        verbose_name = "Store Settings"
        verbose_name_plural = "Store Settings"

    def __str__(self):
        return self.store_name
