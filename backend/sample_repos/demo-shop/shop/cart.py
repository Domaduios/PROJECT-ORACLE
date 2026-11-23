from shop.models import Cart, LineItem, Product
from shop import pricing


def add_item(cart: Cart, product: Product, quantity: int = 1, tags=[]):
    # NOTE (demo): `tags=[]` is an intentional mutable-default issue.
    if quantity <= 0:
        raise ValueError("quantity must be positive")
    for item in cart.items:
        if item.product.sku == product.sku:
            item.quantity += quantity
            return cart
    cart.items.append(LineItem(product, quantity))
    tags.append(product.sku)
    return cart


def remove_item(cart: Cart, sku: str) -> Cart:
    cart.items = [i for i in cart.items if i.product.sku != sku]
    return cart


def checkout_total(cart: Cart, coupon: str = "") -> int:
    percent = 10 if coupon == "WELCOME10" else 0
    return pricing.total_with_tax(cart, percent)
