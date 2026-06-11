from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import Product, Category, CartItem, Order, OrderItem


def _get_session(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


DEFAULT_CATEGORIES = [
    ('fas fa-mobile-alt', 'Smartphones'),
    ('fas fa-laptop', 'Laptops'),
    ('fas fa-headphones', 'Audio'),
    ('fas fa-tv', 'TVs'),
    ('fas fa-camera', 'Cameras'),
    ('fas fa-gamepad', 'Gaming'),
]

DEFAULT_FEATURES = [
    ('fas fa-shipping-fast', 'Free Shipping', 'On all orders over $50 anywhere in the world'),
    ('fas fa-undo-alt', 'Easy Returns', '30-day hassle-free return policy'),
    ('fas fa-lock', 'Secure Payment', '100% secure transactions guaranteed'),
    ('fas fa-headset', '24/7 Support', 'Dedicated support team always ready'),
]


def index(request):
    categories = Category.objects.all()
    featured = Product.objects.filter(is_featured=True)[:8]
    bestsellers = Product.objects.filter(is_bestseller=True)[:8]
    all_products = Product.objects.all()[:16]
    return render(request, 'shop/index.html', {
        'categories': categories,
        'featured': featured,
        'bestsellers': bestsellers,
        'all_products': all_products,
        'default_categories': DEFAULT_CATEGORIES,
        'default_features': DEFAULT_FEATURES,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related = Product.objects.filter(category=product.category).exclude(pk=product.pk)[:4]
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'related': related,
    })


def bestseller(request):
    products = Product.objects.filter(is_bestseller=True)
    categories = Category.objects.all()
    return render(request, 'shop/bestseller.html', {
        'products': products,
        'categories': categories,
    })


def cart(request):
    session_key = _get_session(request)
    items = CartItem.objects.filter(session_key=session_key).select_related('product')
    total = sum(item.subtotal for item in items)
    return render(request, 'shop/cart.html', {
        'items': items,
        'total': total,
    })


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    session_key = _get_session(request)
    qty = int(request.POST.get('quantity', 1))
    item, created = CartItem.objects.get_or_create(session_key=session_key, product=product)
    if not created:
        item.quantity += qty
    else:
        item.quantity = qty
    item.save()
    messages.success(request, f'"{product.name}" added to cart.')
    return redirect('cart')


def update_cart(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, session_key=_get_session(request))
    qty = int(request.POST.get('quantity', 1))
    if qty > 0:
        item.quantity = qty
        item.save()
    else:
        item.delete()
    return redirect('cart')


def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, session_key=_get_session(request))
    item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart')


def checkout(request):
    session_key = _get_session(request)
    items = CartItem.objects.filter(session_key=session_key).select_related('product')
    total = sum(item.subtotal for item in items)

    if request.method == 'POST':
        if not items.exists():
            messages.error(request, 'Your cart is empty.')
            return redirect('cart')

        order = Order.objects.create(
            session_key=session_key,
            first_name=request.POST.get('first_name', ''),
            last_name=request.POST.get('last_name', ''),
            email=request.POST.get('email', ''),
            phone=request.POST.get('phone', ''),
            address=request.POST.get('address', ''),
            city=request.POST.get('city', ''),
            country=request.POST.get('country', ''),
            zip_code=request.POST.get('zip_code', ''),
            total=total,
        )
        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
            )
        items.delete()
        messages.success(request, f'Order #{order.pk} placed successfully! Thank you.')
        return redirect('index')

    return render(request, 'shop/checkout.html', {
        'items': items,
        'total': total,
    })



def contact(request):
    if request.method == 'POST':
        # Extract form fields
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', 'Contact Form Submission').strip()
        message_body = request.POST.get('message', '').strip()

        # Build email content
        full_message = f"From: {name} <{email}>\n\nMessage:\n{message_body}"

        # Send email (requires EMAIL_* settings in settings.py)
        try:
            send_mail(
                subject,
                full_message,
                settings.DEFAULT_FROM_EMAIL,
                [settings.DEFAULT_FROM_EMAIL],
                fail_silently=False,
            )
            messages.success(request, 'Your message has been sent. We will get back to you soon!')
        except Exception as e:
            # If email fails, still show a message but note the error for debugging
            messages.error(request, f'Failed to send message: {e}')
        return redirect('contact')
    return render(request, 'shop/contact.html')



def handler404(request, exception):
    return render(request, 'shop/404.html', status=404)
