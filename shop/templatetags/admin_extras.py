from datetime import timedelta
from django import template
from django.contrib.auth.models import User
from django.db.models import Sum
from django.utils import timezone
from shop.models import Product, Category, Order

register = template.Library()


@register.inclusion_tag('admin/_dashboard_stats.html', takes_context=True)
def shop_dashboard(context):
    week_ago = timezone.now() - timedelta(days=7)
    week_revenue = Order.objects.filter(created_at__gte=week_ago).aggregate(s=Sum('total'))['s'] or 0
    request = context.get('request')
    user = request.user if request else context.get('user')
    return {
        'request': request,
        'user': user,
        'products_count': Product.objects.count(),
        'categories_count': Category.objects.count(),
        'orders_count': Order.objects.count(),
        'new_orders_count': Order.objects.filter(status='new').count(),
        'users_count': User.objects.count(),
        'low_stock_count': Product.objects.filter(stock__lt=5, stock__gt=0).count(),
        'out_of_stock_count': Product.objects.filter(stock=0).count(),
        'week_revenue': int(week_revenue),
        'recent_orders': Order.objects.select_related('user').order_by('-created_at')[:6],
        'low_stock_products': Product.objects.filter(stock__lt=5).order_by('stock')[:6],
    }
