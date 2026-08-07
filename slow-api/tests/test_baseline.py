"""Baseline tests: happy path, no caching yet.

These tests pass out of the box and demonstrate that the endpoint works
(slow, but correct). The caching tests in test_caching.py are the task.
"""


def test_recommendations_returns_products(client):
    """Endpoint returns recommendations."""
    res = client.get("/recommendations?user_id=user_0")
    assert res.status_code == 200
    data = res.json()
    assert data["user_id"] == "user_0"
    assert len(data["products"]) > 0
    assert "id" in data["products"][0]
    assert "name" in data["products"][0]
    assert "score" in data["products"][0]


def test_recommendations_respects_limit(client):
    """Limit parameter works."""
    res = client.get("/recommendations?user_id=user_0&limit=5")
    assert len(res.json()["products"]) <= 5


def test_recommendations_unknown_user(client):
    """Unknown user returns 404 (no interactions)."""
    res = client.get("/recommendations?user_id=nonexistent")
    assert res.status_code == 404


def test_health_check(client):
    """Basic health endpoint."""
    assert client.get("/health").status_code == 200
