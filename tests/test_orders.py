"""Happy-path tests. These pass out of the box and should keep passing."""

from tests.conftest import order_body


def test_create_order_returns_priced_total(client):
    res = client.post("/orders", json=order_body())
    assert res.status_code == 201
    data = res.json()
    # COFFEE is 1800 cents, qty 2 -> 3600
    assert data["total_cents"] == 3600
    assert data["status"] == "created"
    assert data["customerId"] == "c1"


def test_create_order_records_one_charge(client):
    client.post("/orders", json=order_body())
    charges = client.get("/charges").json()
    assert charges["count"] == 1


def test_get_and_list_orders(client):
    created = client.post("/orders", json=order_body()).json()
    fetched = client.get(f"/orders/{created['orderId']}").json()
    assert fetched["orderId"] == created["orderId"]
    assert len(client.get("/orders").json()) == 1


def test_unknown_customer_is_rejected(client):
    body = order_body()
    body["customerId"] = "nope"
    assert client.post("/orders", json=body).status_code == 400


def test_unknown_sku_is_rejected(client):
    body = {"customerId": "c1", "items": [{"sku": "NOPE", "qty": 1}]}
    assert client.post("/orders", json=body).status_code == 400
