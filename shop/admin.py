from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import Category, Product, ProductImage, Order, OrderItem
from .admin_forms import ProductAdminForm

admin.site.site_header = 'TulMarket'
admin.site.site_title = 'TulMarket Admin'
admin.site.index_title = 'Главная'
admin.site.enable_nav_sidebar = False


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['icon_preview', 'name', 'slug', 'products_count']
    list_display_links = ['icon_preview', 'name']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']

    fieldsets = (
        ('Основное', {
            'fields': ('name', 'slug', 'icon'),
            'description': 'Название категории (например, «Перфораторы»). Иконка — эмодзи (⚒️, 🔩, 🪚).',
        }),
    )

    @admin.display(description='')
    def icon_preview(self, obj):
        return format_html('<span style="font-size:24px">{}</span>', obj.icon)

    @admin.display(description='Товаров')
    def products_count(self, obj):
        return obj.products.count()


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductAdminForm
    list_display = ['image_thumb', 'name', 'category', 'brand', 'price_display', 'stock_display', 'badges', 'rating']
    list_display_links = ['image_thumb', 'name']
    list_filter = ['category', 'is_new', 'is_hot', 'brand']
    search_fields = ['name', 'brand', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'gallery_preview']
    save_on_top = True

    fieldsets = (
        ('📦 Основное', {
            'fields': ('name', ('category', 'brand'), 'slug'),
        }),
        ('💰 Цена и остаток', {
            'fields': (('price', 'old_price', 'stock'), ('deposit',)),
            'description': 'Цена — аренда за сутки. Залог берётся при выдаче и возвращается при сдаче инструмента.',
        }),
        ('🖼️ Фотографии', {
            'fields': ('new_images', 'gallery_preview'),
            'description': 'Выберите несколько фото сразу — удерживайте Ctrl при выборе файлов.',
        }),
        ('📝 Описание', {
            'fields': ('short_description', 'description', 'features'),
            'description': 'Характеристики — каждая с новой строки.',
        }),
        ('⭐ Метки', {
            'fields': (('is_new', 'is_hot'), ('rating', 'created_at')),
        }),
    )

    @admin.display(description='Текущая галерея')
    def gallery_preview(self, obj):
        if not obj or not obj.pk:
            return mark_safe('<div style="color:var(--muted);font-size:13px">Загруженные фото появятся здесь после сохранения товара.</div>')
        images = list(obj.images.all())
        if not images and not obj.image:
            return mark_safe('<div style="color:var(--muted);font-size:13px">Пока нет загруженных фото.</div>')
        items = []
        if obj.image:
            try:
                items.append(
                    f'<div style="position:relative;border:2px solid #8b5cf6;border-radius:10px;overflow:hidden">'
                    f'<img src="{obj.image.url}" style="width:120px;height:120px;object-fit:cover;display:block" />'
                    f'<span style="position:absolute;bottom:0;left:0;right:0;background:rgba(139,92,246,0.9);color:white;'
                    f'padding:4px;font-size:11px;text-align:center;font-weight:700">ГЛАВНОЕ</span></div>'
                )
            except Exception:
                pass
        for im in images:
            try:
                items.append(
                    f'<div style="border:1px solid #334155;border-radius:10px;overflow:hidden">'
                    f'<img src="{im.image.url}" style="width:120px;height:120px;object-fit:cover;display:block" /></div>'
                )
            except Exception:
                pass
        return mark_safe(f'<div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:8px">{"".join(items)}</div>')

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        files = form.cleaned_data.get('new_images') or []
        if files:
            first_is_main = not obj.image and not obj.images.exists()
            for idx, f in enumerate(files):
                if first_is_main and idx == 0:
                    obj.image = f
                    obj.save(update_fields=['image'])
                else:
                    ProductImage.objects.create(product=obj, image=f)

    @admin.display(description='')
    def image_thumb(self, obj):
        url = obj.display_image
        if url:
            return format_html(
                '<img src="{}" style="width:48px;height:48px;border-radius:8px;object-fit:cover" '
                'onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'inline-block\'">'
                '<span style="display:none;font-size:28px">{}</span>',
                url, obj.category.icon
            )
        return format_html('<span style="font-size:28px">{}</span>', obj.category.icon)

    @admin.display(description='Цена', ordering='price')
    def price_display(self, obj):
        if obj.old_price and obj.old_price > obj.price:
            return format_html(
                '<b>{} сум</b><br><small style="text-decoration:line-through;opacity:.6">{} сум</small>',
                f'{int(obj.price):,}'.replace(',', ' '),
                f'{int(obj.old_price):,}'.replace(',', ' '),
            )
        return format_html('<b>{} сум</b>', f'{int(obj.price):,}'.replace(',', ' '))

    @admin.display(description='Остаток', ordering='stock')
    def stock_display(self, obj):
        if obj.stock == 0:
            color, text = '#ef4444', 'Нет'
        elif obj.stock < 5:
            color, text = '#f59e0b', f'Мало ({obj.stock})'
        else:
            color, text = '#10b981', f'{obj.stock} шт.'
        return format_html(
            '<span style="background:{}22;color:{};padding:3px 10px;border-radius:6px;'
            'font-size:12px;font-weight:700">{}</span>',
            color, color, text,
        )

    @admin.display(description='Метки')
    def badges(self, obj):
        out = []
        if obj.is_new:
            out.append('<span style="background:#10b98122;color:#10b981;padding:2px 8px;border-radius:5px;font-size:11px;font-weight:700">NEW</span>')
        if obj.is_hot:
            out.append('<span style="background:#ef444422;color:#ef4444;padding:2px 8px;border-radius:5px;font-size:11px;font-weight:700">HOT</span>')
        return mark_safe(' '.join(out)) if out else '—'


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'product', 'preview', 'order']
    list_editable = ['order']
    list_filter = ['product__category']

    @admin.display(description='Превью')
    def preview(self, obj):
        if obj.image:
            try:
                return format_html(
                    '<img src="{}" style="width:60px;height:60px;border-radius:6px;object-fit:cover" />',
                    obj.image.url,
                )
            except Exception:
                return '—'
        return '—'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'price', 'quantity', 'subtotal_display']
    fields = ['product', 'price', 'quantity', 'subtotal_display']

    @admin.display(description='Сумма')
    def subtotal_display(self, obj):
        return format_html('<b>{} сум</b>', f'{int(obj.price * obj.quantity):,}'.replace(',', ' '))


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'full_name', 'phone', 'total_display', 'status_badge', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['full_name', 'phone', 'email', 'id']
    readonly_fields = ['created_at', 'total']
    inlines = [OrderItemInline]

    fieldsets = (
        ('Покупатель', {
            'fields': ('user', 'full_name', 'phone', 'email'),
        }),
        ('Доставка', {
            'fields': ('address', 'comment'),
        }),
        ('Статус и сумма', {
            'fields': ('status', 'total', 'created_at'),
        }),
    )

    @admin.display(description='Сумма', ordering='total')
    def total_display(self, obj):
        return format_html('<b>{} сум</b>', f'{int(obj.total):,}'.replace(',', ' '))

    @admin.display(description='Статус', ordering='status')
    def status_badge(self, obj):
        colors = {
            'new': ('#f59e0b', 'Новый'),
            'processing': ('#3b82f6', 'В обработке'),
            'shipped': ('#a855f7', 'Отправлен'),
            'delivered': ('#10b981', 'Доставлен'),
        }
        color, text = colors.get(obj.status, ('#94a3b8', obj.get_status_display()))
        return format_html(
            '<span style="background:{}22;color:{};padding:4px 10px;border-radius:99px;'
            'font-size:11px;font-weight:700">{}</span>',
            color, color, text,
        )
