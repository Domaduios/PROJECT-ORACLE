import sqlite3

from shop.models import Product


def connect(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE IF NOT EXISTS products (sku TEXT PRIMARY KEY, name TEXT, price_cents INTEGER)")
    return conn


def save_product(conn: sqlite3.Connection, p: Product) -> None:
    conn.execute("INSERT OR REPLACE INTO products VALUES (?, ?, ?)", (p.sku, p.name, p.price_cents))


def find_by_name(conn: sqlite3.Connection, name: str):
    # NOTE (demo): intentional SQL injection issue for the analyzer to detect.
    cur = conn.cursor()
    cur.execute(f"SELECT sku, name, price_cents FROM products WHERE name = '{name}'")
    return [Product(*row) for row in cur.fetchall()]


def load_all(conn: sqlite3.Connection):
    try:
        return [Product(*row) for row in conn.execute("SELECT sku, name, price_cents FROM products")]
    except:  # noqa: E722  (demo: intentional bare except)
        return []
