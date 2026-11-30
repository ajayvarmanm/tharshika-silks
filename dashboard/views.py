
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q, Count, Sum
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth import logout
from django.core.paginator import Paginator
from django.utils.dateparse import parse_date

from store.models import (
    Category,
    Product,
    Offer,
    PilgrimCombo,
    Testimonial,
    StoreSettings,
    GalleryBanner,
)

from .forms import (
    ShopAdminCreationForm,
    ShopAdminEditForm,
    CategoryForm,
    CategoryReassignmentForm,
    ProductForm,
    OfferForm,
    PilgrimComboForm,
    TestimonialForm,
    StoreSettingsForm,
    UserProfileForm,
    DashboardPasswordChangeForm,
    GalleryBannerForm,
)


from .models import DashboardPermission, ActivityLog, UserProfile

User = get_user_model()


class DashboardLoginView(LoginView):
    template_name = 'dashboard/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        return '/dashboard/'

    def form_valid(self, form):
        response = super().form_valid(form)

        log_activity(
            self.request.user,
            'login',
            'Authentication',
            'Successfully logged in to the dashboard.'
        )

        return response

@login_required(login_url='/dashboard/login/')
def dashboard_logout(request):

    log_activity(
        request.user,
        'logout',
        'Authentication',
        'Successfully logged out of the dashboard.'
    )

    logout(request)

    return redirect('/dashboard/login/')


def get_shop_admin_or_404(user_id):
    shop_admin_group = get_object_or_404(
        Group,
        name="Shop Admin"
    )

    return get_object_or_404(
        User,
        id=user_id,
        groups=shop_admin_group,
        is_superuser=False
    )


def check_tab_permission(user, tab_name):
    """Allow Super Admin or Shop Admin with the specified tab permission."""
    if user.is_superuser:
        return

    has_permission = DashboardPermission.objects.filter(
        user=user,
        tab_name=tab_name,
        is_enabled=True
    ).exists()

    if not has_permission:
        raise PermissionDenied

def log_activity(user, action, module, description):
    """
    Save a successful dashboard action to ActivityLog.
    """
    ActivityLog.objects.create(
        user=user,
        action=action,
        module=module,
        description=description
    )



def get_dashboard_context(user, active_tab):
    """Common dashboard context used by dashboard pages."""
    return {
        "total_products": Product.objects.filter(is_active=True).count(),
        "total_categories": Category.objects.count(),
        "active_offers": Offer.objects.filter(is_active=True).count(),
        "active_combos": PilgrimCombo.objects.filter(is_active=True).count(),
        "user_profile": UserProfile.objects.get_or_create(user=user)[0],
        "active_tab": active_tab,
        "allowed_tabs": list(
            DashboardPermission.objects.filter(
                user=user,
                is_enabled=True
            ).values_list('tab_name', flat=True)
        ) if not user.is_superuser else [
            key for key, label in DashboardPermission.TAB_CHOICES
        ],
    }


def get_filtered_products(request):
    """Return products filtered by search, category, status and stock."""
    products = Product.objects.select_related(
        'category'
    ).all().order_by('-created_at')

    search_query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()
    status = request.GET.get('status', '').strip()
    stock_status = request.GET.get('stock', '').strip()

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )

    if category_id:
        products = products.filter(category_id=category_id)

    if status == 'active':
        products = products.filter(is_active=True)
    elif status == 'inactive':
        products = products.filter(is_active=False)

    if stock_status == 'in_stock':
        products = products.filter(stock_quantity__gt=0)
    elif stock_status == 'out_of_stock':
        products = products.filter(stock_quantity=0)

    return products
def get_filtered_offers(request):
    offers = Offer.objects.prefetch_related(
        'products',
        'categories'
    ).all()

    search = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()

    if search:
        offers = offers.filter(
            Q(title__icontains=search)
            | Q(subtitle__icontains=search)
            | Q(description__icontains=search)
        )

    if status == 'active':
        offers = offers.filter(is_active=True)
    elif status == 'inactive':
        offers = offers.filter(is_active=False)
    elif status == 'current':
        offers = [
            offer for offer in offers if offer.is_current
        ]
    elif status == 'expired':
        offers = [
            offer for offer in offers if offer.is_expired
        ]

    return offers


def get_filtered_combos(request):
    combos = PilgrimCombo.objects.all()

    search = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    featured = request.GET.get('featured', '').strip()

    if search:
        combos = combos.filter(
            Q(name__icontains=search)
            | Q(description__icontains=search)
            | Q(items__icontains=search)
            | Q(combo_type__icontains=search)
        )

    if status == 'active':
        combos = combos.filter(is_active=True)
    elif status == 'inactive':
        combos = combos.filter(is_active=False)

    if featured == 'yes':
        combos = combos.filter(is_featured=True)
    elif featured == 'no':
        combos = combos.filter(is_featured=False)

    return combos

def get_filtered_testimonials(request):
    testimonials = Testimonial.objects.all().order_by(
        'sort_order',
        '-id'
    )

    search = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    featured = request.GET.get('featured', '').strip()

    if search:
        testimonials = testimonials.filter(
            Q(customer_name__icontains=search)
            | Q(location__icontains=search)
            | Q(review__icontains=search)
        )

    if status == 'active':
        testimonials = testimonials.filter(is_active=True)
    elif status == 'inactive':
        testimonials = testimonials.filter(is_active=False)

    if featured == 'yes':
        testimonials = testimonials.filter(is_featured=True)
    elif featured == 'no':
        testimonials = testimonials.filter(is_featured=False)

    return testimonials


def get_filtered_gallery_banners(request):
    items = GalleryBanner.objects.all()

    search = request.GET.get('q', '').strip()
    content_type = request.GET.get('content_type', '').strip()
    status = request.GET.get('status', '').strip()

    if search:
        items = items.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(alt_text__icontains=search)
        )

    if content_type in ['banner', 'gallery']:
        items = items.filter(content_type=content_type)

    if status == 'active':
        items = items.filter(is_active=True)
    elif status == 'inactive':
        items = items.filter(is_active=False)

    return items.order_by('sort_order', '-created_at')


def get_analytics_context():

    total_products = Product.objects.count()
    active_products = Product.objects.filter(is_active=True).count()
    inactive_products = Product.objects.filter(is_active=False).count()

    total_stock = Product.objects.aggregate(
        total=Sum('stock_quantity')
    )['total'] or 0

    in_stock_products = Product.objects.filter(
        stock_quantity__gt=0
    ).count()

    out_of_stock_products = Product.objects.filter(
        stock_quantity=0
    ).count()

    category_analytics = Category.objects.annotate(
        product_count=Count('products')
    ).order_by('-product_count')

    all_offers = Offer.objects.all()

    current_offers = sum(
        1 for offer in all_offers if offer.is_current
    )

    expired_offers = sum(
        1 for offer in all_offers if offer.is_expired
    )

    return {
        'analytics_total_products': total_products,
        'analytics_active_products': active_products,
        'analytics_inactive_products': inactive_products,
        'analytics_total_stock': total_stock,
        'analytics_in_stock': in_stock_products,
        'analytics_out_of_stock': out_of_stock_products,
        'category_analytics': category_analytics,
        'analytics_total_categories': Category.objects.count(),
        'analytics_total_offers': Offer.objects.count(),
        'analytics_active_offers': Offer.objects.filter(
            is_active=True
        ).count(),
        'analytics_current_offers': current_offers,
        'analytics_expired_offers': expired_offers,
        'analytics_active_combos': PilgrimCombo.objects.filter(
            is_active=True
        ).count(),
        'analytics_total_testimonials': Testimonial.objects.count(),
    }
def get_activity_logs_context(request):
    logs = ActivityLog.objects.select_related('user').all()

    # Shop Admin can view only their own activity logs
    if not request.user.is_superuser:
        logs = logs.filter(user=request.user)

    search = request.GET.get('q', '').strip()
    action = request.GET.get('action', '').strip()
    module = request.GET.get('module', '').strip()
    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()

    if search:
        logs = logs.filter(
            Q(description__icontains=search)
            | Q(module__icontains=search)
            | Q(user__username__icontains=search)
        )

    if action in dict(ActivityLog.ACTION_CHOICES):
        logs = logs.filter(action=action)

    if module:
        logs = logs.filter(module__icontains=module)

    parsed_date_from = parse_date(date_from) if date_from else None
    parsed_date_to = parse_date(date_to) if date_to else None

    if parsed_date_from:
        logs = logs.filter(timestamp__date__gte=parsed_date_from)

    if parsed_date_to:
        logs = logs.filter(timestamp__date__lte=parsed_date_to)

    logs = logs.order_by('-timestamp')

    paginator = Paginator(logs, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    return {
        'activity_logs': page_obj,
        'activity_logs_page': page_obj,
        'activity_logs_total': paginator.count,
        'activity_search': search,
        'activity_action': action,
        'activity_module': module,
        'activity_date_from': date_from,
        'activity_date_to': date_to,
    }

@login_required(login_url='/dashboard/login/')
def dashboard_home(request):

    active_tab = request.GET.get('tab', 'dashboard')

    if not request.user.is_superuser:

        if active_tab in ['users', 'permissions']:
            raise PermissionDenied

        has_permission = DashboardPermission.objects.filter(
            user=request.user,
            tab_name=active_tab,
            is_enabled=True
        ).exists()

        if not has_permission:

            first_allowed_tab = DashboardPermission.objects.filter(
                user=request.user,
                is_enabled=True
            ).values_list('tab_name', flat=True).first()

            if first_allowed_tab:
                return redirect(
                    f'/dashboard/?tab={first_allowed_tab}'
                )

            raise PermissionDenied

    form = ShopAdminCreationForm()
    category_form = CategoryForm()

    categories = Category.objects.all().order_by(
        'sort_order',
        'name'
    )

    if request.method == 'POST':

        if not request.user.is_superuser:
            raise PermissionDenied

        form = ShopAdminCreationForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Shop Admin account created successfully."
            )

            return redirect('/dashboard/?tab=users')

        active_tab = 'users'

    shop_admins = None
    selected_admin = None
    enabled_tabs = []

    if request.user.is_superuser and active_tab in [
        'users',
        'permissions'
    ]:

        shop_admin_group = Group.objects.filter(
            name="Shop Admin"
        ).first()

        if shop_admin_group:
            shop_admins = shop_admin_group.user_set.all().order_by(
                'username'
            )
        else:
            shop_admins = []

    if request.user.is_superuser and active_tab == 'permissions':

        admin_id = request.GET.get('admin_id')

        if admin_id:
            selected_admin = get_shop_admin_or_404(admin_id)

            enabled_tabs = list(
                DashboardPermission.objects.filter(
                    user=selected_admin,
                    is_enabled=True
                ).values_list('tab_name', flat=True)
            )

    context = {
        **get_dashboard_context(request.user, active_tab),

        "shop_admin_form": form,
        "shop_admins": shop_admins,
        "selected_admin": selected_admin,
        "enabled_tabs": enabled_tabs,
        "tab_choices": DashboardPermission.TAB_CHOICES,

        "category_form": category_form,
        "categories": categories,
    }

    if active_tab == 'products':
        context.update({
            'products': get_filtered_products(request),
            'product_categories': categories,
            'search_query': request.GET.get('q', ''),
            'selected_category': request.GET.get('category', ''),
            'selected_status': request.GET.get('status', ''),
            'selected_stock': request.GET.get('stock', ''),
        })
    if active_tab == 'offers':
        context.update({
            'offers': get_filtered_offers(request),
            'offer_form': OfferForm(),
            'search_query': request.GET.get('q', ''),
            'selected_status': request.GET.get('status', ''),
        })

    if active_tab == 'pilgrim_combos':
        context.update({
            'pilgrim_combos': get_filtered_combos(request),
            'combo_form': PilgrimComboForm(),
            'search_query': request.GET.get('q', ''),
            'selected_status': request.GET.get('status', ''),
            'selected_featured': request.GET.get('featured', ''),
        })
    if active_tab == 'testimonials':
        context.update({
            'testimonials': get_filtered_testimonials(request),
            'testimonial_form': TestimonialForm(),
            'search_query': request.GET.get('q', ''),
            'selected_status': request.GET.get('status', ''),
            'selected_featured': request.GET.get('featured', ''),
        })
    if active_tab == 'store_info':
        store_settings = StoreSettings.objects.first()
        context.update({
            'store_settings': store_settings,
            'store_settings_form': StoreSettingsForm(
                instance=store_settings
            ),
        })
    if active_tab == 'analytics':
        context.update(get_analytics_context()) 
    if active_tab == 'activity_logs':
        context.update(get_activity_logs_context(request))
    if active_tab == 'gallery':
        context.update({
            'gallery_banners': get_filtered_gallery_banners(request),
            'gallery_form': GalleryBannerForm(),
            'search_query': request.GET.get('q', ''),
            'selected_content_type': request.GET.get('content_type', ''),
            'selected_status': request.GET.get('status', ''),
            'total_gallery_images': GalleryBanner.objects.filter(
                content_type='gallery'
            ).count(),
            'total_homepage_banners': GalleryBanner.objects.filter(
                content_type='banner'
            ).count(),
            'active_gallery_items': GalleryBanner.objects.filter(
                is_active=True
            ).count(),
        })
        
    if active_tab == 'dashboard':
        store_settings = StoreSettings.objects.first()

        context['store_settings'] = store_settings
  
    return render(
        request,
        "dashboard/index.html",
        context
    )

    # Dashboard home - load store logo
    if active_tab == 'dashboard':
        store_settings = StoreSettings.objects.first()

        context.update({
            'store_settings': store_settings,
        })



# --------------------------------------------------
# CATEGORY MANAGEMENT
# --------------------------------------------------

@login_required(login_url='/dashboard/login/')
@require_POST
def create_category(request):

    check_tab_permission(request.user, 'categories')

    form = CategoryForm(
        request.POST,
        request.FILES
    )

    if form.is_valid():
        category = form.save()

        log_activity(
            request.user,
            'created',
            'Categories',
            f"Created category '{category.name}'."
        )

        messages.success(
            request,
            "Category created successfully."
        )
    else:
        messages.error(
            request,
            "Please check the category details and try again."
        )

    return redirect('/dashboard/?tab=categories')


@login_required(login_url='/dashboard/login/')
def edit_category(request, category_id):

    check_tab_permission(request.user, 'categories')

    category = get_object_or_404(
        Category,
        id=category_id
    )

    if request.method == 'POST':

        form = CategoryForm(
            request.POST,
            request.FILES,
            instance=category
        )

        if form.is_valid():
            updated_category = form.save()

            log_activity(
                request.user,
                'updated',
                'Categories',
                f"Updated category '{updated_category.name}'."
            )

            messages.success(
                request,
                "Category updated successfully."
            )

            return redirect('/dashboard/?tab=categories')

        messages.error(
            request,
            "Please correct the errors and try again."
        )

    else:
        form = CategoryForm(instance=category)

    context = {
        **get_dashboard_context(request.user, 'category_edit'),
        'form': form,
        'category_form': form,
        'category': category,
        'categories': Category.objects.all().order_by(
            'sort_order',
            'name'
        ),
    }

    return render(
        request,
        'dashboard/index.html',
        context
    )


@login_required(login_url='/dashboard/login/')
@require_POST
def delete_category(request, category_id):

    check_tab_permission(request.user, 'categories')

    category = get_object_or_404(
        Category,
        id=category_id
    )

    form = CategoryReassignmentForm(
        request.POST,
        category=category
    )

    if form.is_valid():

        replacement = form.cleaned_data.get(
            'replacement_category'
        )

        with transaction.atomic():

            category_name = category.name

            product_count = Product.objects.filter(
                category=category
            ).count()

            if product_count:
                Product.objects.filter(
                    category=category
                ).update(
                    category=replacement
                )

            category.delete()

            log_activity(
                request.user,
                'deleted',
                'Categories',
                f"Deleted category '{category_name}'."
            )

        messages.success(
            request,
            f"Category deleted successfully. {product_count} product(s) reassigned."
        )

    else:
        messages.error(
            request,
            "Please select a valid replacement category."
        )

    return redirect('/dashboard/?tab=categories')


# --------------------------------------------------
# PRODUCT MANAGEMENT
# --------------------------------------------------

@login_required(login_url='/dashboard/login/')
def create_product(request):

    check_tab_permission(request.user, 'products')

    if request.method == 'POST':

        form = ProductForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            product = form.save()
            log_activity(
            request.user,
            'created',
            'Products',
            f"Created product '{product.name}'."
            )

            messages.success(
                request,
                f"Product '{product.name}' created successfully."
            )

            return redirect('/dashboard/?tab=products')

        messages.error(
            request,
            "Please correct the product details and try again."
        )

    else:
        form = ProductForm()

    context = {
        **get_dashboard_context(request.user, 'product_create'),
        'product_form': form,
        'product': None,
        'product_categories': Category.objects.all().order_by(
            'sort_order',
            'name'
        ),
    }

    return render(
        request,
        'dashboard/index.html',
        context
    )


@login_required(login_url='/dashboard/login/')
def edit_product(request, product_id):

    check_tab_permission(request.user, 'products')

    product = get_object_or_404(
        Product,
        id=product_id
    )

    if request.method == 'POST':

        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product
        )

        if form.is_valid():
            updated_product = form.save()

            log_activity(
                request.user,
                'updated',
                'Products',
                f"Updated product '{updated_product.name}'."
            )

            messages.success(
                request,
                f"Product '{updated_product.name}' updated successfully."
            )

            return redirect('/dashboard/?tab=products')

        messages.error(
            request,
            "Please correct the product details and try again."
        )

    else:
        form = ProductForm(instance=product)

    context = {
        **get_dashboard_context(request.user, 'product_edit'),
        'product_form': form,
        'product': product,
        'product_categories': Category.objects.all().order_by(
            'sort_order',
            'name'
        ),
    }

    return render(
        request,
        'dashboard/index.html',
        context
    )


@login_required(login_url='/dashboard/login/')
@require_POST
def delete_product(request, product_id):

    check_tab_permission(request.user, 'products')

    product = get_object_or_404(
        Product,
        id=product_id
    )

    product_name = product.name

    product.delete()

    log_activity(
        request.user,
        'deleted',
        'Products',
        f"Deleted product '{product_name}'."
    )

    messages.success(
        request,
        f"Product '{product_name}' deleted successfully."
    )

    return redirect('/dashboard/?tab=products')

# --------------------------------------------------
# OFFERS & PROMOTIONS MANAGEMENT
# --------------------------------------------------

@login_required(login_url='/dashboard/login/')
def create_offer(request):
    check_tab_permission(request.user, 'offers')

    if request.method == 'POST':
        form = OfferForm(request.POST, request.FILES)

        if form.is_valid():
            offer = form.save()

            log_activity(
                request.user,
                'created',
                'Offers',
                f"Created offer '{offer.title}'."
            )

            messages.success(
                request,
                f"Offer '{offer.title}' created successfully."
            )
            return redirect('/dashboard/?tab=offers')

        messages.error(request, "Please correct the offer details.")

    else:
        form = OfferForm()

    context = {
        **get_dashboard_context(request.user, 'offer_create'),
        'offer_form': form,
        'offer': None,
    }

    return render(request, 'dashboard/index.html', context)


@login_required(login_url='/dashboard/login/')
def edit_offer(request, offer_id):
    check_tab_permission(request.user, 'offers')

    offer = get_object_or_404(Offer, id=offer_id)

    if request.method == 'POST':
        form = OfferForm(
            request.POST,
            request.FILES,
            instance=offer
        )

        if form.is_valid():
            updated_offer = form.save()

            log_activity(
                request.user,
                'updated',
                'Offers',
                f"Updated offer '{updated_offer.title}'."
            )

            messages.success(
                request,
                f"Offer '{updated_offer.title}' updated successfully."
            )
            return redirect('/dashboard/?tab=offers')

        messages.error(request, "Please correct the offer details.")

    else:
        form = OfferForm(instance=offer)

    context = {
        **get_dashboard_context(request.user, 'offer_edit'),
        'offer_form': form,
        'offer': offer,
    }

    return render(request, 'dashboard/index.html', context)


@login_required(login_url='/dashboard/login/')
@require_POST
def delete_offer(request, offer_id):
    check_tab_permission(request.user, 'offers')

    offer = get_object_or_404(Offer, id=offer_id)
    title = offer.title

    offer.delete()

    log_activity(
        request.user,
        'deleted',
        'Offers',
        f"Deleted offer '{title}'."
    )

    messages.success(
        request,
        f"Offer '{title}' deleted successfully."
    )

    return redirect('/dashboard/?tab=offers')
# --------------------------------------------------
# PILGRIM COMBO MANAGEMENT
# --------------------------------------------------

@login_required(login_url='/dashboard/login/')
def create_combo(request):
    check_tab_permission(request.user, 'pilgrim_combos')

    if request.method == 'POST':
        form = PilgrimComboForm(request.POST, request.FILES)

        if form.is_valid():
            combo = form.save()

            log_activity(
                request.user,
                'created',
                'Yatra Combos',
                f"Created combo '{combo.name}'."
            )

            messages.success(
                request,
                f"Combo '{combo.name}' created successfully."
            )
            return redirect('/dashboard/?tab=pilgrim_combos')

        messages.error(request, "Please correct the combo details.")

    else:
        form = PilgrimComboForm()

    context = {
        **get_dashboard_context(request.user, 'combo_create'),
        'combo_form': form,
        'combo': None,
    }

    return render(request, 'dashboard/index.html', context)


@login_required(login_url='/dashboard/login/')
def edit_combo(request, combo_id):
    check_tab_permission(request.user, 'pilgrim_combos')

    combo = get_object_or_404(PilgrimCombo, id=combo_id)

    if request.method == 'POST':
        form = PilgrimComboForm(
            request.POST,
            request.FILES,
            instance=combo
        )

        if form.is_valid():
            updated_combo = form.save()

            log_activity(
                request.user,
                'updated',
                'Yatra Combos',
                f"Updated combo '{updated_combo.name}'."
            )

            messages.success(
                request,
                f"Combo '{updated_combo.name}' updated successfully."
            )
            return redirect('/dashboard/?tab=pilgrim_combos')

        messages.error(request, "Please correct the combo details.")

    else:
        form = PilgrimComboForm(instance=combo)

    context = {
        **get_dashboard_context(request.user, 'combo_edit'),
        'combo_form': form,
        'combo': combo,
    }

    return render(request, 'dashboard/index.html', context)


@login_required(login_url='/dashboard/login/')
@require_POST
def delete_combo(request, combo_id):
    check_tab_permission(request.user, 'pilgrim_combos')

    combo = get_object_or_404(PilgrimCombo, id=combo_id)
    name = combo.name

    combo.delete()

    log_activity(
        request.user,
        'deleted',
        'Yatra Combos',
        f"Deleted combo '{name}'."
    )

    messages.success(
        request,
        f"Combo '{name}' deleted successfully."
    )

    return redirect('/dashboard/?tab=pilgrim_combos')

# --------------------------------------------------
# TESTIMONIAL MANAGEMENT
# --------------------------------------------------

@login_required(login_url='/dashboard/login/')
def create_testimonial(request):
    check_tab_permission(request.user, 'testimonials')

    if request.method == 'POST':
        form = TestimonialForm(request.POST, request.FILES)

        if form.is_valid():
            testimonial = form.save()

            log_activity(
                request.user,
                'created',
                'Testimonials',
                f"Created testimonial from '{testimonial.customer_name}'."
            )

            messages.success(
                request,
                f"Testimonial from '{testimonial.customer_name}' created successfully."
            )

            return redirect('/dashboard/?tab=testimonials')

        messages.error(
            request,
            "Please correct the testimonial details."
        )

    else:
        form = TestimonialForm()

    context = {
        **get_dashboard_context(request.user, 'testimonial_create'),
        'testimonial_form': form,
        'testimonial': None,
    }

    return render(request, 'dashboard/index.html', context)


@login_required(login_url='/dashboard/login/')
def edit_testimonial(request, testimonial_id):
    check_tab_permission(request.user, 'testimonials')

    testimonial = get_object_or_404(
        Testimonial,
        id=testimonial_id
    )

    if request.method == 'POST':
        form = TestimonialForm(
            request.POST,
            request.FILES,
            instance=testimonial
        )

        if form.is_valid():
            updated_testimonial = form.save()

            log_activity(
                request.user,
                'updated',
                'Testimonials',
                f"Updated testimonial from '{updated_testimonial.customer_name}'."
            )

            messages.success(
                request,
                "Testimonial updated successfully."
            )

            return redirect('/dashboard/?tab=testimonials')

        messages.error(
            request,
            "Please correct the testimonial details."
        )

    else:
        form = TestimonialForm(instance=testimonial)

    context = {
        **get_dashboard_context(request.user, 'testimonial_edit'),
        'testimonial_form': form,
        'testimonial': testimonial,
    }

    return render(request, 'dashboard/index.html', context)


@login_required(login_url='/dashboard/login/')
@require_POST
def delete_testimonial(request, testimonial_id):
    check_tab_permission(request.user, 'testimonials')

    testimonial = get_object_or_404(
        Testimonial,
        id=testimonial_id
    )

    customer_name = testimonial.customer_name
    testimonial.delete()

    log_activity(
        request.user,
        'deleted',
        'Testimonials',
        f"Deleted testimonial from '{customer_name}'."
    )

    messages.success(
        request,
        f"Testimonial from '{customer_name}' deleted successfully."
    )

    return redirect('/dashboard/?tab=testimonials')

# --------------------------------------------------
# GALLERY & BANNER MANAGEMENT
# --------------------------------------------------

@login_required(login_url='/dashboard/login/')
def create_gallery_banner(request):

    check_tab_permission(request.user, 'gallery')

    if request.method == 'POST':

        form = GalleryBannerForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            item = form.save()

            log_activity(
                request.user,
                'created',
                'Gallery & Banners',
                f"Created {item.get_content_type_display()}: '{item.title}'."
            )

            messages.success(
                request,
                f"{item.get_content_type_display()} created successfully."
            )

            return redirect('/dashboard/?tab=gallery')

        messages.error(
            request,
            "Please correct the image details and try again."
        )

    else:
        form = GalleryBannerForm()

    context = {
        **get_dashboard_context(request.user, 'gallery'),
        'gallery_form': form,
        'gallery_banners': get_filtered_gallery_banners(request),
        'gallery_create_mode': True,
        'editing_gallery_banner': None,
        'total_gallery_images': GalleryBanner.objects.filter(
            content_type='gallery'
        ).count(),
        'total_homepage_banners': GalleryBanner.objects.filter(
            content_type='banner'
        ).count(),
        'active_gallery_items': GalleryBanner.objects.filter(
            is_active=True
        ).count(),
        'search_query': request.GET.get('q', ''),
        'selected_content_type': request.GET.get('content_type', ''),
        'selected_status': request.GET.get('status', ''),
    }

    return render(
        request,
        'dashboard/index.html',
        context
    )


@login_required(login_url='/dashboard/login/')
def edit_gallery_banner(request, item_id):

    check_tab_permission(request.user, 'gallery')

    item = get_object_or_404(
        GalleryBanner,
        id=item_id
    )

    if request.method == 'POST':

        form = GalleryBannerForm(
            request.POST,
            request.FILES,
            instance=item
        )

        if form.is_valid():

            updated_item = form.save()

            log_activity(
                request.user,
                'updated',
                'Gallery & Banners',
                f"Updated {updated_item.get_content_type_display()}: '{updated_item.title}'."
            )

            messages.success(
                request,
                "Gallery / Banner updated successfully."
            )

            return redirect('/dashboard/?tab=gallery')

        messages.error(
            request,
            "Please correct the image details and try again."
        )

    else:
        form = GalleryBannerForm(instance=item)

    context = {
        **get_dashboard_context(request.user, 'gallery'),
        'gallery_form': form,
        'gallery_banners': get_filtered_gallery_banners(request),
        'gallery_create_mode': False,
        'editing_gallery_banner': item,
        'total_gallery_images': GalleryBanner.objects.filter(
            content_type='gallery'
        ).count(),
        'total_homepage_banners': GalleryBanner.objects.filter(
            content_type='banner'
        ).count(),
        'active_gallery_items': GalleryBanner.objects.filter(
            is_active=True
        ).count(),
        'search_query': request.GET.get('q', ''),
        'selected_content_type': request.GET.get('content_type', ''),
        'selected_status': request.GET.get('status', ''),
    }

    return render(
        request,
        'dashboard/index.html',
        context
    )


@login_required(login_url='/dashboard/login/')
@require_POST
def delete_gallery_banner(request, item_id):

    check_tab_permission(request.user, 'gallery')

    item = get_object_or_404(
        GalleryBanner,
        id=item_id
    )

    item_title = item.title or item.get_content_type_display()

    # Delete stored image files before deleting the database record.
    if item.image:
        item.image.delete(save=False)

    if item.mobile_image:
        item.mobile_image.delete(save=False)

    item.delete()

    log_activity(
        request.user,
        'deleted',
        'Gallery & Banners',
        f"Deleted gallery/banner item '{item_title}'."
    )

    messages.success(
        request,
        f"'{item_title}' deleted successfully."
    )

    return redirect('/dashboard/?tab=gallery')


@login_required(login_url='/dashboard/login/')
@require_POST
def toggle_gallery_banner(request, item_id):

    check_tab_permission(request.user, 'gallery')

    item = get_object_or_404(
        GalleryBanner,
        id=item_id
    )

    item.is_active = not item.is_active
    item.save(update_fields=['is_active'])

    status = 'activated' if item.is_active else 'deactivated'

    log_activity(
        request.user,
        'updated',
        'Gallery & Banners',
        f"'{item.title or item.get_content_type_display()}' was {status}."
    )

    messages.success(
        request,
        f"Gallery / Banner {status} successfully."
    )

    return redirect('/dashboard/?tab=gallery')

# --------------------------------------------------
# STORE INFORMATION MANAGEMENT
# --------------------------------------------------

@login_required(login_url='/dashboard/login/')
def save_store_information(request):

    check_tab_permission(request.user, 'store_info')

    store_settings = StoreSettings.objects.first()

    if request.method == 'POST':

        form = StoreSettingsForm(
            request.POST,
            request.FILES,
            instance=store_settings
        )

        if form.is_valid():

            store_settings = form.save()

            log_activity(
                request.user,
                'updated',
                'Store Information',
                f"Updated store information for '{store_settings.store_name}'."
            )

            messages.success(
                request,
                "Store information updated successfully."
            )

            return redirect('/dashboard/?tab=store_info')

        messages.error(
            request,
            "Please correct the store information details."
        )

    else:

        form = StoreSettingsForm(
            instance=store_settings
        )

    context = {
        **get_dashboard_context(request.user, 'store_info'),
        'store_settings_form': form,
        'store_settings': store_settings,
    }

    return render(
        request,
        'dashboard/index.html',
        context
    )


# --------------------------------------------------
# SHOP ADMIN MANAGEMENT
# --------------------------------------------------

@login_required(login_url='/dashboard/login/')
@require_POST
def toggle_shop_admin(request, user_id):

    if not request.user.is_superuser:
        raise PermissionDenied

    shop_admin = get_shop_admin_or_404(user_id)

    shop_admin.is_active = not shop_admin.is_active
    shop_admin.save(update_fields=['is_active'])

    status = "activated" if shop_admin.is_active else "deactivated"

    log_activity(
        request.user,
        'updated',
        'User Management',
        f"Shop Admin '{shop_admin.username}' was {status}."
    )

    messages.success(
        request,
        f"Shop Admin account {status} successfully."
    )

    return redirect('/dashboard/?tab=users')

@login_required(login_url='/dashboard/login/')
def edit_shop_admin(request, user_id):

    if not request.user.is_superuser:
        raise PermissionDenied

    shop_admin = get_shop_admin_or_404(user_id)

    if request.method == 'POST':
        form = ShopAdminEditForm(
            request.POST,
            request.FILES,
            instance=shop_admin
        )

        if form.is_valid():
            updated_admin = form.save()

            log_activity(
                request.user,
                'updated',
                'User Management',
                f"Updated Shop Admin account '{updated_admin.username}'."
            )

            messages.success(
                request,
                f"Shop Admin '{updated_admin.username}' updated successfully."
            )

            return redirect('/dashboard/?tab=users')

        messages.error(
            request,
            "Please correct the errors and try again."
        )

    else:
        form = ShopAdminEditForm(instance=shop_admin)

    context = {
        **get_dashboard_context(request.user, 'users'),
        'shop_admin_edit_form': form,
        'editing_shop_admin': shop_admin,
    }

    return render(
        request,
        'dashboard/index.html',
        context
    )


@login_required(login_url='/dashboard/login/')
@require_POST
def delete_shop_admin(request, user_id):

    if not request.user.is_superuser:
        raise PermissionDenied

    shop_admin = get_shop_admin_or_404(user_id)

    username = shop_admin.username
    shop_admin.delete()

    log_activity(
        request.user,
        'deleted',
        'User Management',
        f"Deleted Shop Admin account '{username}'."
    )

    messages.success(
        request,
        f"Shop Admin '{username}' deleted successfully."
    )

    return redirect('/dashboard/?tab=users')


@login_required(login_url='/dashboard/login/')
@require_POST
def save_tab_permissions(request, user_id):

    if not request.user.is_superuser:
        raise PermissionDenied

    shop_admin = get_shop_admin_or_404(user_id)

    allowed_tabs = {
        key for key, label in DashboardPermission.TAB_CHOICES
    }

    selected_tabs = set(request.POST.getlist('tabs'))

    if not selected_tabs.issubset(allowed_tabs):
        raise PermissionDenied

    DashboardPermission.objects.filter(
        user=shop_admin
    ).delete()

    DashboardPermission.objects.bulk_create([
        DashboardPermission(
            user=shop_admin,
            tab_name=tab,
            is_enabled=True
        )
        for tab in selected_tabs
    ])

    log_activity(
        request.user,
        'updated',
        'User Management',
        f"Updated dashboard tab permissions for Shop Admin '{shop_admin.username}'."
    )

    messages.success(
        request,
        f"Tab permissions updated for {shop_admin.username}."
    )

    return redirect('/dashboard/?tab=permissions')
# --------------------------------------------------
# PROFILE & SECURITY
# --------------------------------------------------



@login_required(login_url='/dashboard/login/')
def profile_security(request):

    user = request.user
    user_profile, created = UserProfile.objects.get_or_create(user=user)

    profile_form = UserProfileForm(instance=user)
    password_form = DashboardPasswordChangeForm(user=user)

    if request.method == 'POST':

        form_type = request.POST.get('form_type')

        if form_type == 'profile':

            if not user.is_superuser:
                raise PermissionDenied

            profile_form = UserProfileForm(
                request.POST,
                request.FILES,
                instance=user
            )

            if profile_form.is_valid():
                profile_form.save()

                log_activity(
                    user,
                    'updated',
                    'Profile & Security',
                    'Updated own personal information and profile picture.'
                )

                messages.success(
                    request,
                    'Profile information updated successfully.'
                )

                return redirect('/dashboard/profile-security/')

            messages.error(
                request,
                'Please correct the profile details.'
            )

        elif form_type == 'password':

            if not user.is_superuser:
                raise PermissionDenied

            password_form = DashboardPasswordChangeForm(
                user=user,
                data=request.POST
            )

            if password_form.is_valid():
                updated_user = password_form.save()

                update_session_auth_hash(request, updated_user)

                log_activity(
                    updated_user,
                    'updated',
                    'Profile & Security',
                    'Changed own account password.'
                )

                messages.success(
                    request,
                    'Password changed successfully.'
                )

                return redirect('/dashboard/profile-security/')

            messages.error(
                request,
                'Please correct the password details.'
            )

        else:
            raise PermissionDenied

    context = {
        **get_dashboard_context(user, 'profile_security'),
        'profile_form': profile_form,
        'password_form': password_form,
        'profile_user': user,
        'user_profile': user_profile,
    }

    return render(
        request,
        'dashboard/index.html',
        context
    )
