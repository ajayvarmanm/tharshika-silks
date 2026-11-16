
from django.contrib import admin
from .models import (
    Category,
    Offer,
    PilgrimCombo,
    Product,
    StoreSettings,
    Testimonial,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "is_featured", "sort_order")
    list_filter = ("is_featured",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "fabric_type",
        "pricing_summary",
        "pricing_type",
        "is_featured",
        "is_active",
    )

    list_filter = (
        "category",
        "fabric_type",
        "pricing_type",
        "is_featured",
        "is_active",
    )

    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}

    fieldsets = (
        ("Product Information", {
            "fields": (
                "category",
                "name",
                "slug",
                "fabric_type",
                "description",
                "image",
            )
        }),
        ("Pricing Configuration (INR)", {
            "fields": (
                "pricing_type",
                "starting_price",
                "maximum_price",
                "price_label",
            ),
            "description": (
                "Choose how the product price should appear on the website."
            ),
        }),
        ("Display Settings", {
            "fields": (
                "is_featured",
                "is_active",
            )
        }),
    )

    @admin.display(description="Website Price")
    def pricing_summary(self, obj):
        return obj.pricing_display



@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "poster_preview",
        "valid_until",
        "is_active",
        "sort_order",
    )

    list_filter = ("is_active", "valid_until")

    search_fields = ("title", "subtitle", "description")

    list_editable = ("is_active", "sort_order")

    readonly_fields = ("poster_preview",)

    fieldsets = (
        ("Offer Information", {
            "fields": (
                "title",
                "subtitle",
                "description",
            )
        }),
        ("Offer Poster", {
            "fields": (
                "image",
                "poster_preview",
            ),
            "description": (
                "Upload the offer poster. Active offers with images "
                "can appear in the website hero slideshow."
            ),
        }),
        ("Offer Settings", {
            "fields": (
                "valid_until",
                "is_active",
                "sort_order",
            )
        }),
    )

    @admin.display(description="Poster Preview")
    def poster_preview(self, obj):
        if obj and obj.image:
            from django.utils.html import format_html

            return format_html(
                '<img src="{}" width="100" height="75" '
                'style="object-fit:cover;border-radius:6px;" />',
                obj.image.url,
            )

        return "No poster uploaded"


@admin.register(PilgrimCombo)
class PilgrimComboAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "pricing_summary",
        "pricing_type",
        "is_active",
        "sort_order",
    )

    list_filter = (
        "pricing_type",
        "is_active",
    )

    search_fields = ("name", "description", "items")

    fieldsets = (
        ("Combo Information", {
            "fields": (
                "name",
                "description",
                "items",
                "image",
            )
        }),
        ("Pricing Configuration (INR)", {
            "fields": (
                "pricing_type",
                "starting_price",
                "maximum_price",
                "price_label",
            ),
            "description": (
                "Choose how the combo price should appear on the website."
            ),
        }),
        ("Display Settings", {
            "fields": (
                "is_active",
                "sort_order",
            )
        }),
    )

    @admin.display(description="Website Price")
    def pricing_summary(self, obj):
        return obj.pricing_display


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = (
        "customer_name",
        "location",
        "rating",
        "is_active",
        "sort_order",
    )

    list_filter = ("rating", "is_active")
    search_fields = ("customer_name", "location", "review")


@admin.register(StoreSettings)
class StoreSettingsAdmin(admin.ModelAdmin):
    list_display = (
        "store_name",
        "phone",
        "opening_hours",
    )

    def has_add_permission(self, request):
        return not StoreSettings.objects.exists()
