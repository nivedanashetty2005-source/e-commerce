from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from .models import Product, Cart,Order, OrderItem
from .forms import RegisterForm
 


# -----------------------------
# Home
# -----------------------------
def home(request):
    products = Product.objects.all()

    context = {
        'products': products
    }

    return render(request, 'home.html', context)


# -----------------------------
# Product Details
# -----------------------------
def product_detail(request, id):
    product = get_object_or_404(Product, id=id)

    context = {
        'product': product
    }

    return render(request, 'product_detail.html', context)


# -----------------------------
# Register
# -----------------------------
def register(request):

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()

            login(request, user)

            return redirect('home')

    else:

        form = RegisterForm()

    context = {
        'form': form
    }

    return render(request, 'register.html', context)


# -----------------------------
# Login
# -----------------------------
def user_login(request):

    if request.method == "POST":

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('home')

        else:

            context = {
                'error': 'Invalid Username or Password'
            }

            return render(request, 'login.html', context)

    return render(request, 'login.html')


# -----------------------------
# Logout
# -----------------------------
@login_required
def user_logout(request):

    logout(request)

    return redirect('login')


# -----------------------------
# Add To Cart
# -----------------------------
@login_required
def add_to_cart(request, id):

    product = get_object_or_404(Product, id=id)

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product
    )

    if created:
        cart_item.quantity = 1
    else:
        cart_item.quantity += 1

    cart_item.save()

    return redirect('cart')


# -----------------------------
# Cart
# -----------------------------
@login_required
def cart(request):

    cart_items = Cart.objects.filter(user=request.user)

    total = 0

    for item in cart_items:
        total += item.product.price * item.quantity

    context = {
        'cart_items': cart_items,
        'total': total
    }

    return render(request, 'cart.html', context)


# -----------------------------
# Increase Quantity
# -----------------------------
@login_required
def increase_quantity(request, id):

    item = get_object_or_404(
        Cart,
        id=id,
        user=request.user
    )

    item.quantity += 1
    item.save()

    return redirect('cart')


# -----------------------------
# Decrease Quantity
# -----------------------------
@login_required
def decrease_quantity(request, id):

    item = get_object_or_404(
        Cart,
        id=id,
        user=request.user
    )

    if item.quantity > 1:

        item.quantity -= 1
        item.save()

    else:

        item.delete()

    return redirect('cart')


# -----------------------------
# Remove Item
# -----------------------------
@login_required
def remove_item(request, id):

    item = get_object_or_404(
        Cart,
        id=id,
        user=request.user
    )

    item.delete()

    return redirect('cart')


# -----------------------------
# Checkout
# -----------------------------
@login_required
def checkout(request):

    cart_items = Cart.objects.filter(user=request.user)

    total = 0

    for item in cart_items:
        total += item.product.price * item.quantity

    context = {
        'cart_items': cart_items,
        'total': total
    }

    return render(request, 'checkout.html', context)
@login_required
def place_order(request):

    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        return redirect('cart')

    total = 0

    for item in cart_items:
        total += item.product.price * item.quantity

    order = Order.objects.create(
        user=request.user,
        total=total
    )

    for item in cart_items:

        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )

        item.product.stock -= item.quantity
        item.product.save()

    cart_items.delete()

    return redirect('order_success')


@login_required
def order_success(request):

    return render(request, 'order_success.html')


@login_required
def my_orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(
        request,
        'my_orders.html',
        {'orders': orders}
    )