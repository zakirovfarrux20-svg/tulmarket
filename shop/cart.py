from decimal import Decimal
from django.conf import settings
from .models import Product


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart

    def add(self, product, quantity=1, override_quantity=False, rent_days=1):
        rent_days = max(1, int(rent_days or 1))
        pid = str(product.id)
        if pid not in self.cart:
            self.cart[pid] = {
                'quantity': 0,
                'price': str(product.price),
                'rent_days': rent_days,
            }
        if override_quantity:
            self.cart[pid]['quantity'] = quantity
        else:
            self.cart[pid]['quantity'] += quantity
        self.cart[pid]['rent_days'] = rent_days
        self.cart[pid]['price'] = str(product.price)
        self.save()

    def remove(self, product):
        pid = str(product.id)
        if pid in self.cart:
            del self.cart[pid]
            self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        cart = self.cart.copy()
        for product in products:
            cart[str(product.id)]['product'] = product
        for item in cart.values():
            item['price'] = Decimal(item['price'])
            days = max(1, int(item.get('rent_days') or 1))
            item['rent_days'] = days
            item['total_price'] = item['price'] * item['quantity'] * days
            yield item

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        total = Decimal('0')
        for item in self.cart.values():
            price = Decimal(item['price'])
            qty = item['quantity']
            days = max(1, int(item.get('rent_days') or 1))
            total += price * qty * days
        return total

    def get_deposit_total(self):
        ids = list(self.cart.keys())
        if not ids:
            return Decimal('0')
        products = {str(p.id): p for p in Product.objects.filter(id__in=ids)}
        total = Decimal('0')
        for pid, entry in self.cart.items():
            p = products.get(pid)
            if p and p.deposit:
                total += Decimal(p.deposit) * entry['quantity']
        return total

    def clear(self):
        if settings.CART_SESSION_ID in self.session:
            del self.session[settings.CART_SESSION_ID]
        self.save()
