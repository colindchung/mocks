"""SQLite schema for the recommendations engine.

The data model is intentionally simple: users have interactions (clicks,
purchases, etc.), and recommendations are computed by joining interactions
with product metadata. The computation is expensive and repeated often.

DB is seeded with ~10k users, 50k products, and 500k interactions, so any
un-cached recommendation endpoint is visibly slow (several hundred ms).
"""

import os
import sqlite3
from contextlib import contextmanager

DB_PATH = os.environ.get("RECS_DB", "recs.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id   TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id    TEXT PRIMARY KEY,
    name  TEXT NOT NULL,
    category TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS interactions (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id   TEXT NOT NULL REFERENCES users(id),
    product_id TEXT NOT NULL REFERENCES products(id),
    action    TEXT NOT NULL,  -- 'view', 'add_to_cart', 'purchase'
    timestamp TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_interactions_user_time
    ON interactions(user_id, timestamp DESC);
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
