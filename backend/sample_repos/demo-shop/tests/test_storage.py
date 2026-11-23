from shop.models import Product
from shop.storage import connect, find_by_name, load_all, save_product


def test_roundtrip():
    conn = connect()
    save_product(conn, Product("A1", "Apple", 100))
    assert [p.sku for p in load_all(conn)] == ["A1"]


def test_find_by_name():
    conn = connect()
    save_product(conn, Product("A1", "Apple", 100))
    assert find_by_name(conn, "Apple")[0].sku == "A1"
