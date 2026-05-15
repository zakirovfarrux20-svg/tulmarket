from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Avg, Count
from .models import Category, Product, Order, OrderItem, Review
from .cart import Cart
from .forms import OrderForm, CartAddForm, SignupForm, LoginForm


def home(request):
    from datetime import timedelta
    from django.utils import timezone
    from django.db.models import Sum, Count, Q
    categories = Category.objects.all()
    month_ago = timezone.now() - timedelta(days=30)
    new_products = Product.objects.filter(created_at__gte=month_ago).order_by('-created_at')[:8]
    hot_products = (
        Product.objects
        .annotate(sold=Sum('orderitem__quantity'), top_reviews=Count('reviews', filter=Q(reviews__rating=5)))
        .filter(Q(sold__gte=5) | Q(top_reviews__gte=3))
        .order_by('-sold', '-top_reviews')[:8]
    )
    all_products = Product.objects.all()[:12]
    return render(request, 'shop/home.html', {
        'categories': categories,
        'new_products': new_products,
        'hot_products': hot_products,
        'all_products': all_products,
    })


def catalog(request, category_slug=None):
    category = None
    base = Product.objects.all()
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        base = base.filter(category=category)

    available_brands = list(base.values_list('brand', flat=True).distinct().order_by('brand'))
    price_min_db = base.order_by('price').values_list('price', flat=True).first() or 0
    price_max_db = base.order_by('-price').values_list('price', flat=True).first() or 0

    products = base

    q = request.GET.get('q', '').strip()
    if q:
        products = products.filter(Q(name__icontains=q) | Q(brand__icontains=q) | Q(short_description__icontains=q))

    selected_brands = request.GET.getlist('brand')
    if selected_brands:
        products = products.filter(brand__in=selected_brands)

    pmin = request.GET.get('price_min', '').strip()
    pmax = request.GET.get('price_max', '').strip()
    if pmin.isdigit():
        products = products.filter(price__gte=int(pmin))
    if pmax.isdigit():
        products = products.filter(price__lte=int(pmax))

    if request.GET.get('in_stock'):
        products = products.filter(stock__gt=0)
    if request.GET.get('on_sale'):
        products = products.filter(old_price__isnull=False, old_price__gt=0)

    sort = request.GET.get('sort', '')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'rating':
        products = products.order_by('-rating')

    return render(request, 'shop/catalog.html', {
        'category': category,
        'products': products,
        'query': q,
        'sort': sort,
        'available_brands': available_brands,
        'selected_brands': selected_brands,
        'price_min': pmin,
        'price_max': pmax,
        'price_min_db': int(price_min_db),
        'price_max_db': int(price_max_db),
        'in_stock_only': bool(request.GET.get('in_stock')),
        'on_sale_only': bool(request.GET.get('on_sale')),
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)

    if request.method == 'POST' and request.POST.get('action') == 'add_review':
        if not request.user.is_authenticated:
            messages.error(request, 'Чтобы оставить отзыв, войдите в аккаунт.')
            return redirect('shop:login')
        try:
            rating = int(request.POST.get('rating', '5'))
        except ValueError:
            rating = 5
        rating = max(1, min(5, rating))
        text = (request.POST.get('text') or '').strip()
        if not text or len(text) < 5:
            messages.error(request, 'Текст отзыва должен быть не короче 5 символов.')
            return redirect(product.get_absolute_url() + '#reviews')
        if product.reviews.filter(user=request.user).exists():
            messages.warning(request, 'Вы уже оставляли отзыв на этот товар. Один пользователь — один отзыв.')
            return redirect(product.get_absolute_url() + '#reviews')
        author_name = (request.user.first_name or request.user.username).strip()
        Review.objects.create(product=product, user=request.user, author=author_name, rating=rating, text=text)
        messages.success(request, 'Спасибо за отзыв!')
        return redirect(product.get_absolute_url() + '#reviews')

    related = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]
    reviews = product.reviews.all()
    review_stats = reviews.aggregate(avg=Avg('rating'), total=Count('id'))
    user_already_reviewed = (request.user.is_authenticated and product.reviews.filter(user=request.user).exists())

    # Track recently viewed (max 8, current product excluded from list shown)
    recent_ids = request.session.get('recent', [])
    if product.id in recent_ids:
        recent_ids.remove(product.id)
    recent_ids.insert(0, product.id)
    request.session['recent'] = recent_ids[:8]

    recent_products = []
    if len(recent_ids) > 1:
        ids_to_show = [pid for pid in recent_ids if pid != product.id][:4]
        recent_products = list(Product.objects.filter(id__in=ids_to_show))
        recent_products.sort(key=lambda p: ids_to_show.index(p.id))

    return render(request, 'shop/product_detail.html', {
        'product': product,
        'related': related,
        'recent_products': recent_products,
        'reviews': reviews,
        'review_avg': round(review_stats['avg'] or 0, 1),
        'review_total': review_stats['total'] or 0,
        'user_already_reviewed': user_already_reviewed,
        'cart_form': CartAddForm(),
    })


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    form = CartAddForm(request.POST)
    if form.is_valid():
        cd = form.cleaned_data
        cart.add(
            product=product,
            quantity=cd['quantity'],
            override_quantity=cd['override'],
            rent_days=cd.get('rent_days') or 1,
        )
        messages.success(request, f'«{product.name}» добавлен в аренду')
    return redirect('shop:cart_detail')


def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect('shop:cart_detail')


def cart_detail(request):
    cart = Cart(request)
    return render(request, 'shop/cart.html', {'cart': cart})


def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        return redirect('shop:cart_detail')
    initial = {}
    if request.user.is_authenticated:
        initial = {
            'full_name': (request.user.get_full_name() or request.user.username),
            'email': request.user.email,
        }
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.total = cart.get_total_price()
            if request.user.is_authenticated:
                order.user = request.user
            order.save()
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['price'],
                    quantity=item['quantity'],
                    rent_days=int(item.get('rent_days') or 1),
                )
            cart.clear()
            return render(request, 'shop/order_success.html', {'order': order})
    else:
        form = OrderForm(initial=initial)
    return render(request, 'shop/checkout.html', {'form': form, 'cart': cart})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('shop:home')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='shop.auth_backends.EmailOrUsernameBackend')
            messages.success(request, f'Добро пожаловать, {user.first_name}! Ваш логин для входа: {user.username}')
            return redirect('shop:home')
    else:
        form = SignupForm()
    return render(request, 'shop/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('shop:home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'С возвращением, {user.first_name or user.username}!')
            next_url = request.GET.get('next') or request.POST.get('next') or 'shop:home'
            return redirect(next_url)
    else:
        form = LoginForm()
    return render(request, 'shop/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из аккаунта')
    return redirect('shop:home')


@login_required(login_url='shop:login')
def profile_view(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product')
    return render(request, 'shop/profile.html', {'orders': orders})


@require_POST
def wishlist_toggle(request, product_id):
    ids = request.session.get('wishlist', [])
    pid = int(product_id)
    if pid in ids:
        ids.remove(pid)
        added = False
    else:
        ids.append(pid)
        added = True
    request.session['wishlist'] = ids
    request.session.modified = True
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        from django.http import JsonResponse
        return JsonResponse({'added': added, 'count': len(ids)})
    return redirect(request.META.get('HTTP_REFERER', 'shop:home'))


def wishlist_view(request):
    ids = request.session.get('wishlist', [])
    products = Product.objects.filter(id__in=ids)
    return render(request, 'shop/wishlist.html', {'products': products})


INFO_PAGES = {
    "delivery": {
        "title": "Доставка и оплата",
        "icon": "🚚",
        "sections": [
            ("Способы получения", [
                "Самовывоз из пункта проката (ул. Амира Темура, 15, оф. 304) — в день заказа.",
                "Курьер по Ташкенту — за 2 часа, бесплатно при аренде от 500 000 сум.",
                "Доставка манипулятором для крупного инструмента — от 80 000 сум.",
            ]),
            ("Способы оплаты", [
                "UZCARD / HUMO — онлайн на сайте или через QR-код при выдаче.",
                "VISA / Mastercard — онлайн через защищённый шлюз.",
                "Click / Payme — мгновенная оплата с телефона.",
                "Наличными при выдаче инструмента.",
            ]),
            ("Время оформления", [
                "Заказы подтверждаются в течение 30 минут с 9:00 до 20:00.",
                "Заказы, оформленные после 20:00, обрабатываются на следующий день.",
            ]),
        ],
    },
    "rental": {
        "title": "Как взять инструмент в аренду",
        "icon": "⏱️",
        "sections": [
            ("Условия аренды", [
                "Минимальный срок аренды — 1 сутки. Максимальный — 30 суток подряд.",
                "Цена указана за сутки и не зависит от фактического времени использования.",
                "Под каждый инструмент берётся возвратный залог.",
            ]),
            ("Что нужно для оформления", [
                "Паспорт или ID-карта гражданина РУз.",
                "Контактный телефон с подтверждением по SMS.",
                "Оплата первых суток и залог.",
            ]),
            ("Возврат инструмента", [
                "Принимаем инструмент в чистом и исправном виде.",
                "Залог возвращается полностью при отсутствии повреждений.",
                "Просрочка возврата — +50% к ставке за каждые сутки.",
            ]),
        ],
    },
    "warranty": {
        "title": "Что входит в аренду",
        "icon": "✅",
        "sections": [
            ("В стоимость аренды входит", [
                "Исправный инструмент с гарантией работоспособности.",
                "Сервисный осмотр после каждой выдачи.",
                "Базовый комплект расходников (диски, биты, свёрла) — по запросу.",
                "Краткий инструктаж по использованию.",
            ]),
            ("Дополнительно оплачивается", [
                "Доставка инструмента под адрес — от 80 000 сум.",
                "Аренда мастера-оператора — от 150 000 сум/час.",
                "Расширенная страховка от повреждений — +10% к ставке аренды.",
            ]),
            ("Если инструмент сломался не по вашей вине", [
                "Заменим бесплатно в течение 2 часов по Ташкенту.",
                "Время простоя в этом случае не оплачивается.",
            ]),
        ],
    },
    "returns": {
        "title": "Залог и материальная ответственность",
        "icon": "💼",
        "sections": [
            ("Возврат залога", [
                "Залог возвращается полностью при возврате инструмента в исправном виде.",
                "Деньги возвращаются на карту или наличными в течение 3 рабочих дней.",
                "При оплате картой залог замораживается и автоматически возвращается.",
            ]),
            ("Удержания из залога", [
                "Мелкие повреждения и царапины — по факту, на основании дефектного акта.",
                "Утрата комплектующих (зарядное, АКБ, кейс) — по стоимости запчасти.",
                "Серьёзная поломка по вине арендатора — до 100% залога.",
            ]),
            ("Как мы фиксируем состояние", [
                "При выдаче — фото и подпись акта приёма-передачи.",
                "При возврате — повторная фото-фиксация и сверка с актом.",
            ]),
        ],
    },
    "installation": {
        "title": "Доставка и инструктаж",
        "icon": "🛠️",
        "sections": [
            ("Что входит", [
                "Бесплатная доставка инструмента под адрес при аренде от 3 суток.",
                "Краткий инструктаж и проверка работоспособности на месте.",
                "Расходники под задачу (диски, биты, свёрла) — по запросу.",
            ]),
            ("Сопутствующие услуги", [
                "Аренда мастера-оператора — от 150 000 сум/час.",
                "Доставка и забор крупногабаритного инструмента — от 80 000 сум.",
                "Расширенная страховка от повреждений — +10% к стоимости аренды.",
            ]),
            ("Гарантия на работы", [
                "Все услуги доставки и сборки — 30 дней гарантии.",
                "Бесплатный повторный выезд при неисправности по нашей вине.",
            ]),
        ],
    },
    "faq": {
        "title": "Часто задаваемые вопросы",
        "icon": "❓",
        "sections": [
            ("Как считается цена?", [
                "Цена указана за одни сутки аренды.",
                "При заказе вы выбираете количество суток — итог считается автоматически.",
                "Дополнительно берётся возвратный залог.",
            ]),
            ("Как выбрать инструмент под задачу?", [
                "Бетон, кирпич — перфоратор SDS-Plus или SDS-Max.",
                "Дерево, гипсокартон — шуруповёрт, лобзик, циркулярка.",
                "Большие площади — штроборез, бетоносмеситель, генератор.",
                "Не уверены? Напишите задачу в Telegram, подберём бесплатно.",
            ]),
            ("Можно ли продлить аренду?", [
                "Да, напишите нам до окончания текущего срока.",
                "Продление по той же ставке, без переплат.",
                "Возможна корректировка залога при долгой аренде (более 14 дней).",
            ]),
            ("Что если инструмент сломается?", [
                "Сразу свяжитесь с нами — заменим бесплатно в течение 2 часов по Ташкенту.",
                "Время простоя в этом случае не оплачивается.",
                "Поломка по вине арендатора возмещается из залога.",
            ]),
        ],
    },
    "loyalty": {
        "title": "Бонусная программа",
        "icon": "🏆",
        "sections": [
            ("Как копить бонусы", [
                "1% от суммы каждой аренды начисляется бонусами на ваш счёт.",
                "Бонусами можно оплатить до 30% следующего заказа.",
                "Бонусы не сгорают.",
            ]),
            ("Привилегии для постоянных клиентов", [
                "От 5 заказов — статус «Серебро» и кэшбэк 3%.",
                "От 15 заказов — статус «Золото», кэшбэк 5% и сниженный залог.",
                "От 30 заказов — статус «Платина», кэшбэк 7% и приоритетная подача инструмента.",
            ]),
        ],
    },
    "about": {
        "title": "О нас",
        "icon": "🔧",
        "sections": [
            ("ToolRent — прокат инструмента в Узбекистане", [
                "Работаем с 2024 года, более 3000 успешно завершённых аренд.",
                "В каталоге — электро- и бензоинструмент Bosch, Makita, DeWalt, Stihl, Husqvarna.",
                "Бесплатная консультация по подбору под задачу.",
                "Все инструменты проходят сервисный осмотр после каждой аренды.",
            ]),
            ("Наша миссия", [
                "Делаем профессиональный инструмент доступным на час, на день, на неделю.",
                "Экономим время и деньги на ремонте, стройке и хозяйстве.",
            ]),
        ],
    },
    "contacts": {
        "title": "Контакты",
        "icon": "📞",
        "sections": [
            ("Свяжитесь с нами", [
                "Telegram: @Kingmastef — пишите в любое время.",
                "Instagram: @zakirov5605 — фото инструмента и работ.",
                "Email: zakirovfarrux20@gmail.com — ответим в течение часа.",
            ]),
            ("Где нас найти", [
                "г. Ташкент, ул. Амира Темура, 15.",
                "3 этаж, офис 304.",
                "Режим работы: Пн–Сб 9:00–20:00, Вс 10:00–18:00.",
            ]),
        ],
    },
    "privacy": {
        "title": "Политика конфиденциальности",
        "icon": "🔒",
        "sections": [
            ("Какие данные мы собираем", [
                "Имя, телефон, email и адрес — только при оформлении аренды.",
                "Паспортные данные — только в виде скана договора аренды.",
                "Cookies для работы корзины, избранного и аналитики.",
            ]),
            ("Что мы не делаем", [
                "Не передаём ваши данные третьим лицам без вашего согласия.",
                "Не отправляем спам — только уведомления о ваших заказах.",
            ]),
            ("Ваши права", [
                "Запросить удаление аккаунта и всех связанных данных в любой момент.",
                "Получить полную выписку ваших данных по email-запросу.",
            ]),
        ],
    },
    "offer": {
        "title": "Договор аренды",
        "icon": "📄",
        "sections": [
            ("Общие положения", [
                "Настоящий договор регулирует отношения между ToolRent и арендатором.",
                "Оформление заказа на сайте означает согласие с условиями оферты.",
            ]),
            ("Предмет договора", [
                "Компания передаёт во временное пользование инструмент из каталога.",
                "Цены указаны в сумах за сутки и могут меняться без уведомления.",
            ]),
            ("Обязательства сторон", [
                "Компания обязуется предоставить исправный инструмент в указанный срок.",
                "Арендатор обязуется оплатить аренду и вернуть инструмент в исправном виде.",
            ]),
        ],
    },
    "rules": {
        "title": "Правила проката",
        "icon": "📋",
        "sections": [
            ("Регистрация и заказ", [
                "Один пользователь — один аккаунт. Запрещены повторные регистрации.",
                "Для аренды обязательно предоставление паспорта или ID-карты.",
                "Указывайте достоверные контактные данные — иначе заказ может быть отменён.",
            ]),
            ("Ответственность", [
                "Арендатор несёт полную материальную ответственность за арендованный инструмент.",
                "Залог удерживается частично или полностью при возврате с повреждениями.",
                "Арендатор обязан проверить комплектацию при получении.",
            ]),
            ("Споры", [
                "Все спорные ситуации решаются переговорами.",
                "При невозможности — в порядке, установленном законодательством РУз.",
            ]),
        ],
    },
}

def info_page(request, slug):
    page = INFO_PAGES.get(slug)
    if not page:
        from django.http import Http404
        raise Http404("Страница не найдена")
    return render(request, 'shop/info_page.html', {'page': page, 'slug': slug})
