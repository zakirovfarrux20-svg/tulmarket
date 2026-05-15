from decimal import Decimal
from django import template

register = template.Library()


@register.filter
def money(value):
    if value is None or value == '':
        return ''
    try:
        amount = int(Decimal(value))
    except Exception:
        return value
    s = f'{amount:,}'.replace(',', ' ')
    return s
