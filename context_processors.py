from .cart import cart_count as calculate_cart_count


def cart_count(request):
    return {"cart_count": calculate_cart_count(request)}
