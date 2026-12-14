from decimal import Decimal
from .models import Product


CART_SESSION_KEY = "cart"


def get_cart(request):
    """Return cart data with current product records and database prices."""
    cart = request.session.get(CART_SESSION_KEY, {})
    product_ids = [int(pid) for pid in cart.keys() if str(pid).isdigit()]
    products = Product.objects.filter(id__in=product_ids, active=True)
    items = []
    total = Decimal("0.00")

    for product in products:
        quantity = max(1, int(cart.get(str(product.id), 1)))
        line_total = product.price * quantity
        items.append({
            "product": product,
            "quantity": quantity,
            "line_total": line_total,
        })
        total += line_total

    return {"items": items, "total": total}


def cart_count(request):
    cart = request.session.get(CART_SESSION_KEY, {})
    return sum(max(0, int(qty)) for qty in cart.values())
