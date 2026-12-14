from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import CART_SESSION_KEY, get_cart
from .forms import CheckoutForm, SignUpForm
from .models import Order, OrderItem, Product


def home(request):
    query = request.GET.get("q", "").strip()
    products = Product.objects.filter(active=True)
    if query:
        products = products.filter(name__icontains=query)
    return render(request, "store/home.html", {"products": products, "query": query})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, active=True)
    return render(request, "store/product_detail.html", {"product": product})


def cart_view(request):
    return render(request, "store/cart.html", get_cart(request))


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id, active=True)
    cart = request.session.get(CART_SESSION_KEY, {})
    current = int(cart.get(str(product.id), 0))
    if product.stock <= 0:
        messages.error(request, "This product is currently out of stock.")
    elif current >= product.stock:
        messages.error(request, "You cannot add more than the available stock.")
    else:
        cart[str(product.id)] = current + 1
        request.session[CART_SESSION_KEY] = cart
        messages.success(request, f"{product.name} added to your cart.")
    return redirect(request.POST.get("next") or "cart")


@require_POST
def update_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id, active=True)
    try:
        quantity = int(request.POST.get("quantity", "1"))
    except (TypeError, ValueError):
        quantity = 1

    cart = request.session.get(CART_SESSION_KEY, {})
    if quantity <= 0:
        cart.pop(str(product.id), None)
    elif quantity > product.stock:
        messages.error(request, f"Only {product.stock} item(s) are available.")
    else:
        cart[str(product.id)] = quantity
        messages.success(request, "Cart updated.")
    request.session[CART_SESSION_KEY] = cart
    return redirect("cart")


@require_POST
def remove_from_cart(request, product_id):
    cart = request.session.get(CART_SESSION_KEY, {})
    cart.pop(str(product_id), None)
    request.session[CART_SESSION_KEY] = cart
    messages.success(request, "Item removed from cart.")
    return redirect("cart")


@login_required
def checkout(request):
    cart_data = get_cart(request)
    if not cart_data["items"]:
        messages.info(request, "Your cart is empty.")
        return redirect("home")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Re-read products and prices on the server at checkout time.
            with transaction.atomic():
                cart = request.session.get(CART_SESSION_KEY, {})
                product_ids = [int(pid) for pid in cart.keys() if str(pid).isdigit()]
                products = Product.objects.select_for_update().filter(
                    id__in=product_ids, active=True
                )
                product_map = {str(p.id): p for p in products}
                order_lines = []
                total = Decimal("0.00")

                for pid, raw_qty in cart.items():
                    product = product_map.get(str(pid))
                    if not product:
                        form.add_error(None, "A product in your cart is no longer available.")
                        return render(request, "store/checkout.html", {"form": form, **cart_data})
                    try:
                        qty = int(raw_qty)
                    except (TypeError, ValueError):
                        qty = 0
                    if qty < 1 or qty > product.stock:
                        form.add_error(None, f"Insufficient stock for {product.name}.")
                        return render(request, "store/checkout.html", {"form": form, **cart_data})
                    total += product.price * qty
                    order_lines.append((product, qty))

                order = Order.objects.create(
                    user=request.user,
                    full_name=form.cleaned_data["full_name"],
                    email=form.cleaned_data["email"],
                    address=form.cleaned_data["address"],
                    total_amount=total,
                )
                for product, qty in order_lines:
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        quantity=qty,
                        price=product.price,
                    )
                    product.stock -= qty
                    product.save(update_fields=["stock"])

            request.session[CART_SESSION_KEY] = {}
            messages.success(request, f"Order #{order.pk} placed successfully.")
            return redirect("order_history")
    else:
        form = CheckoutForm(initial={
            "full_name": request.user.get_full_name() or request.user.username,
            "email": request.user.email,
        })

    return render(request, "store/checkout.html", {"form": form, **cart_data})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "store/orders.html", {"orders": orders})


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your account has been created.")
            return redirect("home")
    else:
        form = SignUpForm()
    return render(request, "store/signup.html", {"form": form})


# Kept as a named endpoint only; Django's built-in auth URLs are mounted in the
# project URL configuration. This view is not used by the application.
def auth_views_placeholder(request):
    return redirect("login")
