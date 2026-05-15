from datetime import timedelta
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Sum, Q, Count
from django.http import HttpResponseRedirect
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from .models import Category, Product, ProductImage, Order, Review


@staff_member_required
def dashboard(request):
    week_ago = timezone.now() - timedelta(days=7)
    week_revenue = Order.objects.filter(created_at__gte=week_ago).aggregate(s=Sum('total'))['s'] or 0
    return render(request, 'manage/dashboard.html', {
        'products_count': Product.objects.count(),
        'orders_count': Order.objects.count(),
        'new_orders_count': Order.objects.filter(status='new').count(),
        'categories_count': Category.objects.count(),
        'users_count': User.objects.count(),
        'reviews_count': Review.objects.count(),
        'reviews_no_reply': Review.objects.filter(admin_reply='').count(),
        'low_stock_count': Product.objects.filter(stock__lt=5).count(),
        'out_of_stock_count': Product.objects.filter(stock=0).count(),
        'week_revenue': int(week_revenue),
        'recent_orders': Order.objects.order_by('-created_at')[:6],
        'low_stock_products': Product.objects.filter(stock__lt=5).order_by('stock')[:5],
    })


@staff_member_required
def products_list(request):
    q = request.GET.get('q', '').strip()
    cat = request.GET.get('cat', '')
    products = Product.objects.select_related('category').order_by('-created_at')
    if q:
        products = products.filter(Q(name__icontains=q) | Q(brand__icontains=q))
    if cat:
        products = products.filter(category__slug=cat)
    return render(request, 'manage/products_list.html', {
        'products': products,
        'q': q,
        'cat': cat,
        'categories': Category.objects.all(),
    })


@staff_member_required
def product_form(request, pk=None):
    product = get_object_or_404(Product, pk=pk) if pk else None
    if request.method == 'POST':
        data = request.POST
        files = request.FILES.getlist('photos')
        try:
            name = data.get('name', '').strip()
            if not name:
                raise ValueError('Введите название товара')
            category_id = data.get('category')
            if not category_id:
                raise ValueError('Выберите категорию')

            obj = product or Product()
            obj.name = name
            obj.slug = data.get('slug') or slugify(name, allow_unicode=False) or f'product-{Product.objects.count()+1}'
            base_slug = obj.slug
            n = 1
            qs = Product.objects.exclude(pk=obj.pk) if obj.pk else Product.objects.all()
            while qs.filter(slug=obj.slug).exists():
                n += 1
                obj.slug = f'{base_slug}-{n}'
            obj.category_id = category_id
            obj.brand = data.get('brand', '').strip() or 'Generic'
            obj.short_description = data.get('short_description', '').strip()
            obj.description = data.get('description', '').strip()
            obj.features = data.get('features', '').strip()
            obj.price = data.get('price') or 0
            obj.old_price = data.get('old_price') or None
            obj.stock = data.get('stock') or 0
            obj.deposit = data.get('deposit') or None
            obj.save()

            for idx, f in enumerate(files):
                if idx == 0 and not obj.image and not obj.images.exists():
                    obj.image = f
                    obj.save(update_fields=['image'])
                else:
                    ProductImage.objects.create(product=obj, image=f)

            messages.success(request, f'Товар «{obj.name}» {"обновлён" if pk else "добавлен"}.')
            if 'save_and_add' in data:
                return redirect('shop:manage_product_add')
            return redirect('shop:manage_products')
        except ValueError as e:
            messages.error(request, str(e))
    return render(request, 'manage/product_form.html', {
        'product': product,
        'categories': Category.objects.all(),
    })


@staff_member_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, f'Товар «{product.name}» удалён.')
        return redirect('shop:manage_products')
    return render(request, 'manage/confirm_delete.html', {
        'object': product,
        'object_type': 'товар',
        'back_url': reverse('shop:manage_products'),
    })


@staff_member_required
def product_image_delete(request, pk):
    img = get_object_or_404(ProductImage, pk=pk)
    product_id = img.product_id
    img.delete()
    return HttpResponseRedirect(reverse('shop:manage_product_edit', args=[product_id]))


@staff_member_required
def categories_list(request):
    return render(request, 'manage/categories_list.html', {
        'categories': Category.objects.all().order_by('name'),
    })


@staff_member_required
def category_form(request, pk=None):
    category = get_object_or_404(Category, pk=pk) if pk else None
    if request.method == 'POST':
        data = request.POST
        try:
            name = data.get('name', '').strip()
            if not name:
                raise ValueError('Введите название категории')
            obj = category or Category()
            obj.name = name
            obj.icon = data.get('icon', '🔧').strip() or '🔧'
            obj.slug = data.get('slug') or slugify(name, allow_unicode=False) or f'cat-{Category.objects.count()+1}'
            obj.save()
            messages.success(request, f'Категория «{obj.name}» сохранена.')
            return redirect('shop:manage_categories')
        except ValueError as e:
            messages.error(request, str(e))
    return render(request, 'manage/category_form.html', {'category': category})


@staff_member_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        messages.success(request, f'Категория «{category.name}» удалена.')
        return redirect('shop:manage_categories')
    return render(request, 'manage/confirm_delete.html', {
        'object': category,
        'object_type': 'категорию',
        'back_url': reverse('shop:manage_categories'),
    })


@staff_member_required
def orders_list(request):
    status = request.GET.get('status', '')
    orders = Order.objects.order_by('-created_at')
    if status:
        orders = orders.filter(status=status)
    return render(request, 'manage/orders_list.html', {
        'orders': orders,
        'status': status,
        'statuses': Order.STATUS_CHOICES,
    })


@staff_member_required
def users_list(request):
    q = request.GET.get('q', '').strip()
    role = request.GET.get('role', 'customers')
    base = User.objects.annotate(orders_count=Count('orders')).order_by('-date_joined')
    if role == 'admins':
        users = base.filter(Q(is_staff=True) | Q(is_superuser=True))
    else:
        users = base.filter(is_staff=False, is_superuser=False)
    if q:
        users = users.filter(
            Q(username__icontains=q) | Q(email__icontains=q) |
            Q(first_name__icontains=q) | Q(last_name__icontains=q)
        )
    customers_count = base.filter(is_staff=False, is_superuser=False).count()
    admins_count = base.filter(Q(is_staff=True) | Q(is_superuser=True)).count()
    return render(request, 'manage/users_list.html', {
        'users': users,
        'q': q,
        'role': role,
        'customers_count': customers_count,
        'admins_count': admins_count,
    })


@staff_member_required
def user_detail(request, pk):
    u = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action', 'save')
        if action == 'delete':
            if u == request.user:
                messages.error(request, 'Нельзя удалить самого себя.')
            else:
                name = u.username
                u.delete()
                messages.success(request, f'Пользователь «{name}» удалён.')
                return redirect('shop:manage_users')
        else:
            u.username = request.POST.get('username', u.username).strip() or u.username
            u.email = request.POST.get('email', '').strip()
            u.first_name = request.POST.get('first_name', '').strip()
            u.last_name = request.POST.get('last_name', '').strip()
            u.is_active = request.POST.get('is_active') == 'on'
            u.is_staff = request.POST.get('is_staff') == 'on'
            new_password = request.POST.get('new_password', '').strip()
            if new_password:
                if len(new_password) < 4:
                    messages.error(request, 'Пароль должен быть не короче 4 символов.')
                    return redirect('shop:manage_user_detail', pk=pk)
                u.set_password(new_password)
            u.save()
            messages.success(request, f'Данные пользователя «{u.username}» сохранены.')
            return redirect('shop:manage_user_detail', pk=pk)
    orders = u.orders.order_by('-created_at')[:10]
    return render(request, 'manage/user_detail.html', {'u': u, 'orders': orders})


@staff_member_required
def reviews_list(request):
    q = request.GET.get('q', '').strip()
    rating = request.GET.get('rating', '')
    reply = request.GET.get('reply', '')
    product_id = request.GET.get('product', '')
    reviews = Review.objects.select_related('product', 'user').order_by('-created_at')
    if q:
        reviews = reviews.filter(Q(author__icontains=q) | Q(text__icontains=q) | Q(product__name__icontains=q))
    if rating in ('1', '2', '3', '4', '5'):
        reviews = reviews.filter(rating=int(rating))
    if reply == 'with':
        reviews = reviews.exclude(admin_reply='')
    elif reply == 'without':
        reviews = reviews.filter(admin_reply='')
    if product_id.isdigit():
        reviews = reviews.filter(product_id=int(product_id))

    stats = {
        'total': Review.objects.count(),
        'no_reply': Review.objects.filter(admin_reply='').count(),
        'with_reply': Review.objects.exclude(admin_reply='').count(),
        'bad': Review.objects.filter(rating__lte=3).count(),
    }

    return render(request, 'manage/reviews_list.html', {
        'reviews': reviews,
        'q': q,
        'rating': rating,
        'reply': reply,
        'product_id': product_id,
        'stats': stats,
        'products': Product.objects.order_by('name'),
    })


@staff_member_required
def review_reply(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if request.method == 'POST':
        text = (request.POST.get('admin_reply') or '').strip()
        review.admin_reply = text
        review.reply_date = timezone.now() if text else None
        review.save(update_fields=['admin_reply', 'reply_date'])

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            from django.http import JsonResponse
            return JsonResponse({
                'ok': True,
                'has_reply': bool(text),
                'reply_text': text,
                'reply_date': review.reply_date.strftime('%d.%m.%Y') if review.reply_date else '',
            })

        messages.success(request, 'Ответ сохранён.' if text else 'Ответ удалён.')
    ref = request.META.get('HTTP_REFERER') or reverse('shop:manage_reviews')
    base = ref.split('#', 1)[0]
    return redirect(f'{base}#review-{pk}')


@staff_member_required
def review_delete(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if request.method == 'POST':
        author = review.author
        review.delete()
        messages.success(request, f'Отзыв от «{author}» удалён.')
    return redirect(request.META.get('HTTP_REFERER') or 'shop:manage_reviews')


@staff_member_required
def user_add(request):
    as_staff = request.GET.get('as_staff') == '1'
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('new_password', '').strip()
        if not username:
            messages.error(request, 'Введите логин.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Такой логин уже занят.')
        elif not password or len(password) < 4:
            messages.error(request, 'Пароль должен быть не короче 4 символов.')
        else:
            u = User(username=username)
            u.email = request.POST.get('email', '').strip()
            u.first_name = request.POST.get('first_name', '').strip()
            u.last_name = request.POST.get('last_name', '').strip()
            u.is_active = request.POST.get('is_active') == 'on'
            u.is_staff = request.POST.get('is_staff') == 'on'
            u.set_password(password)
            u.save()
            messages.success(request, f'Пользователь «{u.username}» создан.')
            return redirect('shop:manage_user_detail', pk=u.pk)
    return render(request, 'manage/user_detail.html', {'u': None, 'orders': [], 'as_staff_default': as_staff})


@staff_member_required
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related('items__product'), pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save(update_fields=['status'])
            messages.success(request, 'Статус заказа обновлён.')
            return redirect('shop:manage_order_detail', pk=pk)
    return render(request, 'manage/order_detail.html', {
        'order': order,
        'statuses': Order.STATUS_CHOICES,
    })
