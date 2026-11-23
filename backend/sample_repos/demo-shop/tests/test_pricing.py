import pytest

from shop.models import Cart, Product
from shop import pricing
from shop.cart import add_item, checkout_total, remove_item


def make_cart():
    cart = Cart()
    add_item(cart, Product("A1", "Apple", 100), 3)
    add_item(cart, Product("B2", "Bread", 250), 1)
    return cart


def test_subtotal():
    assert pricing.subtotal(make_cart()) == 550


def test_discount_bounds():
    with pytest.raises(ValueError):
        pricing.apply_discount(100, 120)


def test_discount_zero_and_full():
    assert pricing.apply_discount(1000, 0) == 1000
    assert pricing.apply_discount(1000, 100) == 0


def test_checkout_with_coupon():
    assert checkout_total(make_cart(), "WELCOME10") == round(round(550 * 0.9) * 1.14)


def test_merge_same_sku():
    cart = make_cart()
    add_item(cart, Product("A1", "Apple", 100), 2)
    assert len(cart.items) == 2
    assert cart.items[0].quantity == 5


def test_remove_item():
    cart = remove_item(make_cart(), "A1")
    assert [i.product.sku for i in cart.items] == ["B2"]


def test_negative_quantity_rejected():
    with pytest.raises(ValueError):
        add_item(Cart(), Product("C3", "Cheese", 500), 0)
