from django.conf import settings
from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField('Название', max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField('Иконка (emoji)', max_length=10, default='🔧')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('shop:category', args=[self.slug])


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name='Категория')
    name = models.CharField('Название', max_length=200)
    slug = models.SlugField(unique=True)
    brand = models.CharField('Бренд', max_length=100, default='Generic')
    short_description = models.CharField('Краткое описание', max_length=255)
    description = models.TextField('Описание')
    features = models.TextField('Характеристики (по одной на строке)', blank=True)
    price = models.DecimalField('Цена аренды за сутки', max_digits=10, decimal_places=2)
    old_price = models.DecimalField('Старая цена', max_digits=10, decimal_places=2, null=True, blank=True)
    deposit = models.DecimalField('Залог', max_digits=10, decimal_places=2, null=True, blank=True)
    image = models.FileField('Изображение (загрузить)', upload_to='products/', blank=True, null=True)
    image_url = models.URLField('Или ссылка', blank=True)
    extra_image_urls = models.TextField('Доп. ссылки на фото (по одной на строке)', blank=True)
    stock = models.PositiveIntegerField('В наличии', default=10)
    is_new = models.BooleanField('Новинка', default=False)
    is_hot = models.BooleanField('Хит проката', default=False)
    rating = models.DecimalField('Рейтинг', max_digits=3, decimal_places=1, default=5.0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Инструмент'
        verbose_name_plural = 'Инструменты'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('shop:product_detail', args=[self.slug])

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return int(round((self.old_price - self.price) / self.old_price * 100))
        return 0

    @property
    def sku(self):
        return f'TR-{self.id:06d}'

    @property
    def features_list(self):
        return [line.strip() for line in self.features.splitlines() if line.strip()]

    @property
    def avg_rating(self):
        from django.db.models import Avg
        result = self.reviews.aggregate(avg=Avg('rating'))['avg']
        if result is None:
            return self.rating
        return round(result, 1)

    @property
    def reviews_count(self):
        return self.reviews.count()

    @property
    def is_new_auto(self):
        from datetime import timedelta
        from django.utils import timezone
        if not self.created_at:
            return False
        return (timezone.now() - self.created_at) <= timedelta(days=30)

    @property
    def is_hot_auto(self):
        from django.db.models import Sum
        rented = OrderItem.objects.filter(product=self).aggregate(s=Sum('quantity'))['s'] or 0
        if rented >= 5:
            return True
        return self.reviews.filter(rating=5).count() >= 3

    @property
    def display_image(self):
        if self.image:
            try:
                return self.image.url
            except Exception:
                pass
        first = self.images.first()
        if first:
            try:
                return first.image.url
            except Exception:
                pass
        return self.image_url or ''

    @property
    def all_images(self):
        urls = []
        if self.image:
            try:
                urls.append(self.image.url)
            except Exception:
                pass
        for im in self.images.all():
            try:
                urls.append(im.image.url)
            except Exception:
                pass
        if not urls and self.image_url:
            urls.append(self.image_url)
        for line in (self.extra_image_urls or '').splitlines():
            u = line.strip()
            if u and u not in urls:
                urls.append(u)
        return urls


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('processing', 'В обработке'),
        ('shipped', 'Выдан'),
        ('delivered', 'Возвращён'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders', verbose_name='Пользователь')
    full_name = models.CharField('ФИО', max_length=200)
    phone = models.CharField('Телефон', max_length=30)
    email = models.EmailField('Email', blank=True)
    address = models.TextField('Адрес выдачи / самовывоз')
    comment = models.TextField('Комментарий', blank=True)
    total = models.DecimalField('Сумма', max_digits=12, decimal_places=2, default=0)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Заказ аренды'
        verbose_name_plural = 'Заказы аренды'
        ordering = ['-created_at']

    def __str__(self):
        return f'Заказ №{self.id} - {self.full_name}'


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name='Инструмент')
    image = models.FileField('Файл', upload_to='products/')
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Фото инструмента'
        verbose_name_plural = 'Фото инструмента'
        ordering = ['order', 'id']

    def __str__(self):
        return f'Фото #{self.id} для {self.product.name}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    price = models.DecimalField('Цена за сутки', max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField('Количество', default=1)
    rent_days = models.PositiveIntegerField('Срок аренды (дней)', default=1)

    @property
    def subtotal(self):
        days = max(1, self.rent_days or 1)
        return self.price * self.quantity * days

    def __str__(self):
        return f'{self.product.name} × {self.quantity} ({self.rent_days} сут.)'


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', verbose_name='Инструмент')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviews', verbose_name='Пользователь')
    author = models.CharField('Автор', max_length=100)
    rating = models.PositiveSmallIntegerField('Оценка', default=5)
    text = models.TextField('Отзыв')
    created_at = models.DateTimeField('Дата', auto_now_add=True)
    admin_reply = models.TextField('Ответ магазина', blank=True)
    reply_date = models.DateTimeField('Дата ответа', null=True, blank=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author} — {self.product.name} ({self.rating}★)'
