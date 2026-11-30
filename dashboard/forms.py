
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .models import UserProfile
from store.models import (
    Category,
    Product,
    Offer,
    PilgrimCombo,
    Testimonial,
    StoreSettings,
    GalleryBanner,
)

User = get_user_model()


class ShopAdminCreationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    first_name = forms.CharField(
        max_length=150,
        required=True,
        label="First Name"
    )

    last_name = forms.CharField(
        max_length=150,
        required=False,
        label="Last Name"
    )
    
    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
        )
    

    def save(self, commit=True):
        user = super().save(commit=False)

        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.is_staff = False
        user.is_superuser = False

        if commit:
            user.save()

            shop_admin_group, created = Group.objects.get_or_create(
                name="Shop Admin"
            )

            user.groups.add(shop_admin_group)

        return user


class CategoryForm(forms.ModelForm):

    class Meta:
        model = Category

        fields = [
            'name',
            'short_description',
            'image',
            'image_alt_text',
            'is_featured',
            'sort_order',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Enter category name',
                'class': 'form-control',
            }),

            'short_description': forms.Textarea(attrs={
                'placeholder': 'Enter short description',
                'rows': 3,
                'class': 'form-control',
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),

            'sort_order': forms.NumberInput(attrs={
                'min': 0,
                'class': 'form-control',
            }),
        }


class CategoryReassignmentForm(forms.Form):

    replacement_category = forms.ModelChoiceField(
        queryset=Category.objects.none(),
        required=False,
        label="Move products to",
        empty_label="Select replacement category",
        widget=forms.Select(attrs={
            'class': 'form-control',
        })
    )

    def __init__(self, *args, category=None, **kwargs):
        super().__init__(*args, **kwargs)

        if category:
            self.fields['replacement_category'].queryset = (
                Category.objects.exclude(id=category.id)
            )

            self.fields['replacement_category'].required = (
                category.products.exists()
            )

    def clean(self):
        cleaned_data = super().clean()

        replacement = cleaned_data.get('replacement_category')

        if self.fields['replacement_category'].required and not replacement:
            self.add_error(
                'replacement_category',
                'Please select another category before deleting.'
            )

        return cleaned_data


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product

        fields = [
            'name',
            'category',
            'fabric_type',
            'description',
            'image',
            'pricing_type',
            'starting_price',
            'maximum_price',
            'price',
            'original_price',
            'stock_quantity',
            'is_featured',
            'is_active',
        ]

        labels = {
            'name': 'Product Name',
            'category': 'Product Category',
            'fabric_type': 'Fabric Type',
            'description': 'Product Description',
            'image': 'Product Image',
            'pricing_type': 'Pricing Type',
            'starting_price': 'Starting / Minimum Price (₹)',
            'maximum_price': 'Maximum Price (₹)',
            'price': 'Selling Price (₹)',
            'original_price': 'Original / Offer Reference Price (₹)',
            'stock_quantity': 'Available Stock',
            'is_featured': 'Featured Product',
            'is_active': 'Active Status',
        }

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name',
            }),

            'category': forms.Select(attrs={
                'class': 'form-control',
            }),

            'fabric_type': forms.Select(attrs={
                'class': 'form-control',
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter product description',
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),

            'pricing_type': forms.Select(attrs={
                'class': 'form-control',
            }),

            'starting_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01',
            }),

            'maximum_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01',
            }),

            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01',
            }),

            'original_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01',
            }),

            'stock_quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': 1,
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        price = cleaned_data.get('price')
        original_price = cleaned_data.get('original_price')

        if price is not None and price < 0:
            self.add_error(
                'price',
                'Selling price cannot be negative.'
            )

        if original_price is not None and original_price < 0:
            self.add_error(
                'original_price',
                'Original price cannot be negative.'
            )

        if (
            price is not None
            and original_price is not None
            and original_price < price
        ):
            self.add_error(
                'original_price',
                'Original price should be greater than or equal to selling price.'
            )

        return cleaned_data


# ==========================================
# OFFERS & PROMOTIONS FORM
# ==========================================

class OfferForm(forms.ModelForm):

    class Meta:
        model = Offer

        fields = [
            'title',
            'subtitle',
            'description',
            'image',
            'discount_type',
            'discount_value',
            'start_date',
            'valid_until',
            'products',
            'categories',
            'is_active',
            'sort_order',
        ]

        labels = {
            'title': 'Offer Title',
            'subtitle': 'Offer Subtitle',
            'description': 'Offer Description',
            'image': 'Promotional Banner Image',
            'discount_type': 'Discount Type',
            'discount_value': 'Discount Value',
            'start_date': 'Start Date',
            'valid_until': 'End Date',
            'products': 'Applicable Products',
            'categories': 'Applicable Categories',
            'is_active': 'Active Status',
            'sort_order': 'Display Order',
        }

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter offer title',
            }),

            'subtitle': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter offer subtitle',
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter offer description',
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),

            'discount_type': forms.Select(attrs={
                'class': 'form-control',
            }),

            'discount_value': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01',
                'placeholder': 'Enter discount value',
            }),

            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),

            'valid_until': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),

            'products': forms.SelectMultiple(attrs={
                'class': 'form-control',
            }),

            'categories': forms.SelectMultiple(attrs={
                'class': 'form-control',
            }),

            'sort_order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['products'].queryset = Product.objects.order_by('name')
        self.fields['categories'].queryset = Category.objects.order_by('name')


# ==========================================
# PILGRIM COMBO FORM
# ==========================================

class PilgrimComboForm(forms.ModelForm):

    class Meta:
        model = PilgrimCombo

        fields = [
            'name',
            'description',
            'items',
            'image',
            'combo_type',
            'package_quantity',
            'pricing_type',
            'starting_price',
            'maximum_price',
            'price',
            'original_price',
            'price_label',
            'is_featured',
            'is_active',
            'sort_order',
        ]

        labels = {
            'name': 'Combo Name',
            'description': 'Combo Description',
            'items': 'Combo Items',
            'image': 'Combo Image',
            'combo_type': 'Combo Category / Type',
            'package_quantity': 'Package Quantity',
            'pricing_type': 'Pricing Type',
            'starting_price': 'Starting / Minimum Price (₹)',
            'maximum_price': 'Maximum Price (₹)',
            'price': 'Selling Price (₹)',
            'original_price': 'Original Price (₹)',
            'price_label': 'Price Label',
            'is_featured': 'Featured Combo',
            'is_active': 'Active Status',
            'sort_order': 'Display Order',
        }

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter combo name',
            }),

            'description': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter short description',
            }),

            'items': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Enter one item per line',
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),

            'combo_type': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: Temple Visit, Travel Kit',
            }),

            'package_quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'step': 1,
            }),

            'pricing_type': forms.Select(attrs={
                'class': 'form-control',
            }),

            'starting_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01',
            }),

            'maximum_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01',
            }),

            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01',
            }),

            'original_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01',
            }),

            'price_label': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: Per Person, Per Combo',
            }),

            'sort_order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
            }),
        }


# ==========================================
# TESTIMONIAL FORM
# ==========================================

class TestimonialForm(forms.ModelForm):

    class Meta:
        model = Testimonial

        fields = [
            'customer_name',
            'location',
            'review',
            'customer_image',
            'rating',
            'is_featured',
            'is_active',
            'sort_order',
        ]

        labels = {
            'customer_name': 'Customer Name',
            'location': 'Customer Location',
            'review': 'Customer Review',
            'customer_image': 'Customer Photo',
            'rating': 'Customer Rating',
            'is_featured': 'Featured Testimonial',
            'is_active': 'Active Status',
            'sort_order': 'Display Order',
        }

        widgets = {
            'customer_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter customer name',
            }),

            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter customer location',
            }),

            'review': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Enter customer feedback',
            }),

            'customer_image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),

            'rating': forms.Select(attrs={
                'class': 'form-control',
            }),

            'sort_order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
            }),
        }

# ==========================================
# STORE INFORMATION FORM
# ==========================================


class StoreSettingsForm(forms.ModelForm):

    remove_logo = forms.BooleanField(
        required=False,
        label="Remove current store logo",
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )

    class Meta:
        model = StoreSettings

        fields = [
            'store_name',
            'tamil_name',
            'tagline',
            'description',
            'phone',
            'whatsapp_number',
            'email',
            'address',
            'opening_hours',
            'maps_embed_url',
            'maps_direction_url',
            'instagram_url',
            'facebook_url',
            'youtube_url',
            'logo',
            'remove_logo',
        ]

        labels = {
            'store_name': 'Store Name',
            'tamil_name': 'Store Name (Tamil)',
            'tagline': 'Store Tagline',
            'description': 'Store Description',
            'phone': 'Contact Number',
            'whatsapp_number': 'WhatsApp Number',
            'email': 'Email Address',
            'address': 'Full Store Address',
            'opening_hours': 'Business Hours',
            'maps_embed_url': 'Google Maps Embed URL',
            'maps_direction_url': 'Google Maps Direction URL',
            'instagram_url': 'Instagram URL',
            'facebook_url': 'Facebook URL',
            'youtube_url': 'YouTube URL',
            'logo': 'Store Logo',
        }

        widgets = {
            'store_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter store name',
            }),
            'tamil_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Tamil store name',
            }),
            'tagline': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter store tagline',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe your store',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter contact number',
            }),
            'whatsapp_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter WhatsApp number with country code',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter store email',
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter complete store address',
            }),
            'opening_hours': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: 7 AM – 10 PM · Open Daily',
            }),
            'maps_embed_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Google Maps embed URL',
            }),
            'maps_direction_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Google Maps direction URL',
            }),
            'instagram_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Instagram URL',
            }),
            'facebook_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Facebook URL',
            }),
            'youtube_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter YouTube URL',
            }),
            'logo': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)

        uploaded_logo = self.files.get(self.add_prefix('logo'))
        remove_logo = self.cleaned_data.get('remove_logo')

        if remove_logo and not uploaded_logo:
            if instance.logo:
                instance.logo.delete(save=False)

            instance.logo = None

        if commit:
            instance.save()
            self.save_m2m()

        return instance

# ==========================================
# PROFILE & SECURITY FORMS
# ==========================================


class UserProfileForm(forms.ModelForm):

    profile_image = forms.ImageField(
        required=False,
        label="Profile Picture",
        widget=forms.FileInput(attrs={
            'class': 'profile-upload-input',
            'accept': 'image/*',
        })
    )

    remove_profile_image = forms.BooleanField(
        required=False,
        label="Remove Current Profile Picture"
    )

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
        ]

        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter username',
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter first name',
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter last name',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user_profile, _ = UserProfile.objects.get_or_create(
            user=self.instance
        )

    def save(self, commit=True):
        user = super().save(commit=commit)

        uploaded_image = self.cleaned_data.get('profile_image')
        remove_image = self.cleaned_data.get('remove_profile_image')

        if uploaded_image:
            if self.user_profile.profile_image:
                self.user_profile.profile_image.delete(save=False)

            self.user_profile.profile_image = uploaded_image
            self.user_profile.save()

        elif remove_image:
            if self.user_profile.profile_image:
                self.user_profile.profile_image.delete(save=False)

            self.user_profile.profile_image = None
            self.user_profile.save()

        return user


class ShopAdminEditForm(forms.ModelForm):

    profile_image = forms.ImageField(
        required=False,
        label="Profile Picture",
        widget=forms.FileInput(attrs={
            'accept': 'image/*',
            'class': 'profile-upload-input',
        })
    )

    remove_profile_image = forms.BooleanField(
        required=False,
        label="Remove Current Profile Picture"
    )

    new_password = forms.CharField(
        required=False,
        label="New Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Leave blank to keep current password',
            'autocomplete': 'new-password',
        })
    )

    confirm_password = forms.CharField(
        required=False,
        label="Confirm New Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm new password',
            'autocomplete': 'new-password',
        })
    )

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
        ]

        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            self.user_profile, _ = UserProfile.objects.get_or_create(
                user=self.instance
            )
        else:
            self.user_profile = None

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('new_password')
        confirm_password = cleaned_data.get('confirm_password')

        if password or confirm_password:
            if not password:
                self.add_error(
                    'new_password',
                    'Please enter the new password.'
                )

            if not confirm_password:
                self.add_error(
                    'confirm_password',
                    'Please confirm the new password.'
                )
            elif password != confirm_password:
                self.add_error(
                    'confirm_password',
                    'Passwords do not match.'
                )

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=commit)

        if self.user_profile:
            uploaded_image = self.cleaned_data.get('profile_image')
            remove_image = self.cleaned_data.get('remove_profile_image')

            if uploaded_image:
                if self.user_profile.profile_image:
                    self.user_profile.profile_image.delete(save=False)

                self.user_profile.profile_image = uploaded_image
                self.user_profile.save()

            elif remove_image:
                if self.user_profile.profile_image:
                    self.user_profile.profile_image.delete(save=False)

                self.user_profile.profile_image = None
                self.user_profile.save()

        new_password = self.cleaned_data.get('new_password')

        if new_password:
            user.set_password(new_password)

            if commit:
                user.save(update_fields=['password'])

        return user



class DashboardPasswordChangeForm(PasswordChangeForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        password_settings = {
            'old_password': {
                'autocomplete': 'current-password',
                'placeholder': 'Enter your current password',
            },
            'new_password1': {
                'autocomplete': 'new-password',
                'placeholder': 'Enter your new password',
            },
            'new_password2': {
                'autocomplete': 'new-password',
                'placeholder': 'Confirm your new password',
            },
        }

        for field_name, settings in password_settings.items():
            self.fields[field_name].widget.attrs.update({
                'class': 'form-control',
                **settings,
            })


# ==========================================
# GALLERY & BANNERS FORM
# ==========================================

class GalleryBannerForm(forms.ModelForm):

    class Meta:
        model = GalleryBanner

        fields = [
            'content_type',
            'title',
            'description',
            'image',
            'mobile_image',
            'alt_text',
            'button_text',
            'button_url',
            'sort_order',
            'is_active',
        ]

        labels = {
            'content_type': 'Content Type',
            'title': 'Title',
            'description': 'Description',
            'image': 'Main Image',
            'mobile_image': 'Mobile Banner Image',
            'alt_text': 'Image Alt Text',
            'button_text': 'Button Text',
            'button_url': 'Button Link',
            'sort_order': 'Display Order',
            'is_active': 'Active Status',
        }

        widgets = {
            'content_type': forms.Select(attrs={
                'class': 'form-control',
            }),

            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter banner or gallery title',
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter image description',
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),

            'mobile_image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),

            'alt_text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Describe the image for SEO and accessibility',
            }),

            'button_text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: Shop Now',
            }),

            'button_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://example.com',
            }),

            'sort_order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
            }),
        }
