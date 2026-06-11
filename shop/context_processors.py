from .models import CartItem


def cart_count(request):
    if not request.session.session_key:
        return {'cart_count': 0, 'cart_total': '0.00'}
    items = CartItem.objects.filter(session_key=request.session.session_key)
    count = sum(i.quantity for i in items)
    total = sum(i.subtotal for i in items)
    return {'cart_count': count, 'cart_total': f'{total:.2f}'}
