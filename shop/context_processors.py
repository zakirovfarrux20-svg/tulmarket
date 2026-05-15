from .cart import Cart
from .models import Category


def cart(request):
    return {'cart': Cart(request)}


def categories(request):
    return {'all_categories': Category.objects.all()}


def wishlist(request):
    ids = request.session.get('wishlist', [])
    return {'wishlist_ids': set(ids), 'wishlist_count': len(ids)}
