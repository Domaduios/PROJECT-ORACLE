from shop.models import Cart

TAX_RATE = 0.14


def subtotal(cart: Cart) -> int:
    return sum(item.total_cents for item in cart.items)


def apply_discount(amount_cents: int, percent: float) -> int:
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    return round(amount_cents * (1 - percent / 100))


def total_with_tax(cart: Cart, discount_percent: float = 0) -> int:
    discounted = apply_discount(subtotal(cart), discount_percent)
    return round(discounted * (1 + TAX_RATE))
