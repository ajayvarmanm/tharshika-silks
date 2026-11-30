
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'dashboard'

urlpatterns = [
    path(
        '',
        views.dashboard_home,
        name='home'
    ),
    path(
    'profile-security/',
    views.profile_security,
    name='profile_security'
    ),

    # CATEGORY MANAGEMENT
    path(
        'categories/create/',
        views.create_category,
        name='create_category'
    ),

    path(
        'categories/<int:category_id>/edit/',
        views.edit_category,
        name='edit_category'
    ),

    path(
        'categories/<int:category_id>/delete/',
        views.delete_category,
        name='delete_category'
    ),

    # PRODUCT MANAGEMENT
    path(
        'products/create/',
        views.create_product,
        name='create_product'
    ),

    path(
        'products/<int:product_id>/edit/',
        views.edit_product,
        name='edit_product'
    ),

    path(
        'products/<int:product_id>/delete/',
        views.delete_product,
        name='delete_product'
    ),

    # OFFERS & PROMOTIONS MANAGEMENT
    path(
        'offers/create/',
        views.create_offer,
        name='create_offer'
    ),

    path(
        'offers/<int:offer_id>/edit/',
        views.edit_offer,
        name='edit_offer'
    ),

    path(
        'offers/<int:offer_id>/delete/',
        views.delete_offer,
        name='delete_offer'
    ),

    # PILGRIM COMBO MANAGEMENT
    path(
        'pilgrim-combos/create/',
        views.create_combo,
        name='create_combo'
    ),

    path(
        'pilgrim-combos/<int:combo_id>/edit/',
        views.edit_combo,
        name='edit_combo'
    ),

    path(
        'pilgrim-combos/<int:combo_id>/delete/',
        views.delete_combo,
        name='delete_combo'
    ),
    # TESTIMONIAL MANAGEMENT
    path(
        'testimonials/create/',
        views.create_testimonial,
        name='create_testimonial'
    ),
    path(
        'testimonials/<int:testimonial_id>/edit/',
        views.edit_testimonial,
        name='edit_testimonial'
    ),
    path(
        'testimonials/<int:testimonial_id>/delete/',
        views.delete_testimonial,
        name='delete_testimonial'
    ),


    # GALLERY & BANNER MANAGEMENT

    path(
        'gallery/create/',
        views.create_gallery_banner,
        name='create_gallery_banner'
    ),

    path(
        'gallery/<int:item_id>/edit/',
        views.edit_gallery_banner,
        name='edit_gallery_banner'
    ),

    path(
        'gallery/<int:item_id>/delete/',
        views.delete_gallery_banner,
        name='delete_gallery_banner'
    ),

    path(
        'gallery/<int:item_id>/toggle/',
        views.toggle_gallery_banner,
        name='toggle_gallery_banner'
    ),

        # STORE INFORMATION MANAGEMENT
    path(
        'store-information/save/',
        views.save_store_information,
        name='save_store_information'
    ),

    # DASHBOARD LOGIN
    path(
        'login/',
        views.DashboardLoginView.as_view(),
        name='login'
    ),

    # SHOP ADMIN MANAGEMENT
    path(
        'shop-admin/<int:user_id>/toggle/',
        views.toggle_shop_admin,
        name='toggle_shop_admin'
    ),
    path(
    'shop-admin/<int:user_id>/edit/',
    views.edit_shop_admin,
    name='edit_shop_admin'
    ),

    path(
        'shop-admin/<int:user_id>/delete/',
        views.delete_shop_admin,
        name='delete_shop_admin'
    ),

    path(
        'shop-admin/<int:user_id>/permissions/',
        views.save_tab_permissions,
        name='save_tab_permissions'
    ),

    # DASHBOARD LOGOUT
    path(
    'logout/',
    views.dashboard_logout,
    name='logout'
),
]
