"""=== THE TASK ===============================================================

These tests describe an idempotent `POST /orders`. They FAIL against the
starter code. Make them pass.

They're marked `xfail(strict=True)`, so:
  * right now they show up as "xfailed" (expected failure) and the suite is green,
  * once you implement idempotency they'll pass, which -- because strict=True --
    flips them to "XPASS = failure" to remind you to delete the xfail marker.

So the workflow is: implement -> remove the `@pytest.mark.xfail(...)` line ->
tests go green for real.

The interface here assumes an `Idempotency-Key` HTTP header. That's a
suggestion, not a requirement -- if you design a different interface, adjust
the tests to match and be ready to explain the tradeoff.
============================================================================="""

import concurrent.futures

import pytest

from tests.conftest import order_body

IDEM = "strict=True: delete this marker once idempotency works"


@pytest.mark.xfail(reason=IDEM, strict=True)
def test_same_key_same_body_returns_original_order(client):
    h = {"Idempotency-Key": "key-1"}
    first = client.post("/orders", json=order_body(), headers=h).json()
    second = client.post("/orders", json=order_body(), headers=h).json()
    # Same logical request -> same order, not a new one.
    assert first["orderId"] == second["orderId"]


@pytest.mark.xfail(reason=IDEM, strict=True)
def test_same_key_charges_exactly_once(client):
    h = {"Idempotency-Key": "key-2"}
    client.post("/orders", json=order_body(), headers=h)
    client.post("/orders", json=order_body(), headers=h)
    assert client.get("/charges").json()["count"] == 1


def test_different_keys_create_different_orders(client):
    # This already passes on the starter code and must KEEP passing: an
    # idempotency layer must not over-dedup distinct requests.
    a = client.post("/orders", json=order_body(), headers={"Idempotency-Key": "a"}).json()
    b = client.post("/orders", json=order_body(), headers={"Idempotency-Key": "b"}).json()
    assert a["orderId"] != b["orderId"]
    assert client.get("/charges").json()["count"] == 2


@pytest.mark.xfail(reason=IDEM, strict=True)
def test_same_key_different_body_is_a_conflict(client):
    """Reusing a key for a *different* request should not silently succeed.
    Returning 409 Conflict is the conventional behavior."""
    h = {"Idempotency-Key": "key-3"}
    client.post("/orders", json=order_body(), headers=h)
    other = {"customerId": "c1", "items": [{"sku": "MUG", "qty": 1}]}
    res = client.post("/orders", json=other, headers=h)
    assert res.status_code == 409


@pytest.mark.xfail(reason="STRETCH: " + IDEM, strict=True)
def test_concurrent_duplicate_requests_charge_once(client):
    """Two identical requests racing each other must still charge once.
    A naive check-then-insert has a race here; a UNIQUE constraint doesn't."""
    h = {"Idempotency-Key": "race"}

    def fire():
        return client.post("/orders", json=order_body(), headers=h).status_code

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda _: fire(), range(2)))

    assert client.get("/charges").json()["count"] == 1
