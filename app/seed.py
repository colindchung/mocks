"""Seed a small catalog and a couple of customers so the app feels alive."""

from app.db import get_conn

CUSTOMERS = [
    ("c1", "Ada Lovelace"),
    ("c2", "Grace Hopper"),
]

PRODUCTS = [
    # sku, name, price in cents
    ("COFFEE", "Bag of Coffee", 1800),
    ("MUG", "Ceramic Mug", 1200),
    ("FILTER", "Paper Filters (100)", 600),
    ("GRINDER", "Hand Grinder", 4500),
]


def seed_if_empty() -> None:
    with get_conn() as conn:
        already = conn.execute("SELECT COUNT(*) AS n FROM products").fetchone()["n"]
        if already:
            return
        conn.executemany("INSERT INTO customers (id, name) VALUES (?, ?)", CUSTOMERS)
        conn.executemany(
            "INSERT INTO products (sku, name, price_cents) VALUES (?, ?, ?)",
            PRODUCTS,
        )
