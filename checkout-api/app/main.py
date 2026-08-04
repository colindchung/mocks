"""Checkout API.

  === YOUR TASK ===========================================================
  `POST /orders` is NOT safe to retry. If a client sends the same request
  twice -- a network retry, a double-click, an impatient refresh -- it
  creates TWO orders and charges the customer TWICE.

  Make `POST /orders` idempotent so that a retried request returns the
  original result and never charges twice.

  The failing tests in tests/test_idempotency.py define "done". The web UI
  at http://localhost:8000 lets you reproduce the bug by hand (the
  "Send twice" button).
  =========================================================================

Notes:
- The interface is up to you. A common approach is an `Idempotency-Key`
  request header supplied by the client. Think about: same key + same body,
  same key + a DIFFERENT body, key scope, and two identical requests racing
  each other at the same time (the stretch test).
- `charges` is the observable side effect. "Charged exactly once" is the bar.
"""

import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException

from app.db import get_conn, init_db
from app.models import CreateOrderRequest, OrderOut
from app.seed import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_if_empty()
    yield


app = FastAPI(title="Checkout API", lifespan=lifespan)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_order(conn, order_id: str) -> OrderOut:
    order = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None:
        raise HTTPException(status_code=404, detail="order not found")
    rows = conn.execute(
        """
        SELECT oi.sku, oi.qty, p.name, p.price_cents
        FROM order_items oi JOIN products p ON p.sku = oi.sku
        WHERE oi.order_id = ?
        """,
        (order_id,),
    ).fetchall()
    return OrderOut(
        orderId=order["id"],
        customerId=order["customer_id"],
        total_cents=order["total_cents"],
        status=order["status"],
        created_at=order["created_at"],
        items=[
            {
                "sku": r["sku"],
                "name": r["name"],
                "qty": r["qty"],
                "unit_price_cents": r["price_cents"],
            }
            for r in rows
        ],
    )


@app.post("/orders", response_model=OrderOut, status_code=201)
def create_order(body: CreateOrderRequest) -> OrderOut:
    with get_conn() as conn:
        customer = conn.execute(
            "SELECT id FROM customers WHERE id = ?", (body.customerId,)
        ).fetchone()
        if customer is None:
            raise HTTPException(status_code=400, detail="unknown customer")

        # Price every line from the catalog (never trust a client-sent price)
        # and compute the total.
        total = 0
        priced_items = []
        for item in body.items:
            product = conn.execute(
                "SELECT sku, price_cents FROM products WHERE sku = ?", (item.sku,)
            ).fetchone()
            if product is None:
                raise HTTPException(status_code=400, detail=f"unknown sku: {item.sku}")
            total += product["price_cents"] * item.qty
            priced_items.append((item.sku, item.qty))

        order_id = str(uuid.uuid4())
        conn.execute(
            "INSERT INTO orders (id, customer_id, total_cents, status, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (order_id, body.customerId, total, "created", _now()),
        )
        conn.executemany(
            "INSERT INTO order_items (order_id, sku, qty) VALUES (?, ?, ?)",
            [(order_id, sku, qty) for sku, qty in priced_items],
        )

        # --- The charge: the side effect that must happen at most once. ---
        conn.execute(
            "INSERT INTO charges (id, order_id, amount_cents, created_at)"
            " VALUES (?, ?, ?, ?)",
            (str(uuid.uuid4()), order_id, total, _now()),
        )

        return _load_order(conn, order_id)


@app.get("/orders", response_model=list[OrderOut])
def list_orders() -> list[OrderOut]:
    with get_conn() as conn:
        ids = [r["id"] for r in conn.execute(
            "SELECT id FROM orders ORDER BY created_at DESC"
        ).fetchall()]
        return [_load_order(conn, oid) for oid in ids]


@app.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: str) -> OrderOut:
    with get_conn() as conn:
        return _load_order(conn, order_id)


@app.get("/customers")
def list_customers():
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM customers").fetchall()]


@app.get("/products")
def list_products():
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM products").fetchall()]


@app.get("/charges")
def list_charges():
    """Inspect the side effect. `count` is what the tests assert on."""
    with get_conn() as conn:
        rows = [dict(r) for r in conn.execute(
            "SELECT * FROM charges ORDER BY created_at DESC"
        ).fetchall()]
        return {"count": len(rows), "charges": rows}


@app.post("/reset")
def reset():
    """Convenience for demos/tests: wipe orders + charges, keep the catalog."""
    with get_conn() as conn:
        conn.execute("DELETE FROM charges")
        conn.execute("DELETE FROM order_items")
        conn.execute("DELETE FROM orders")
    return {"ok": True}


@app.get("/")
def index():
    """The UI is the separate React app in ./frontend. This is a pure JSON API.
    Interactive API docs are at /docs."""
    return {"service": "checkout-api", "ui": "http://localhost:5173", "docs": "/docs"}
