"""SQLite access + schema.

We use the stdlib `sqlite3` module (no ORM) on purpose: the code stays short
and readable, and the database has *real* constraints you can lean on when you
implement idempotency (hint: a UNIQUE index is your friend).

The DB path is controlled by the ORDERS_DB env var so tests can point at a
throwaway file. In the container it lives on a mounted volume so data survives
restarts.
"""

import os
import sqlite3
from contextlib import contextmanager

DB_PATH = os.environ.get("ORDERS_DB", "orders.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id   TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    sku         TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    price_cents INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    id          TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL REFERENCES customers(id),
    total_cents INTEGER NOT NULL,
    status      TEXT NOT NULL,
    created_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS order_items (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT NOT NULL REFERENCES orders(id),
    sku      TEXT NOT NULL REFERENCES products(sku),
    qty      INTEGER NOT NULL
);

-- The "side effect" that makes double-submission observable. Every successful
-- order creates exactly one charge. If retries create two charges, the
-- customer got double-charged -- which is the bug you're here to fix.
CREATE TABLE IF NOT EXISTS charges (
    id           TEXT PRIMARY KEY,
    order_id     TEXT NOT NULL REFERENCES orders(id),
    amount_cents INTEGER NOT NULL,
    created_at   TEXT NOT NULL
);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_conn():
    conn = connect()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(SCHEMA)
