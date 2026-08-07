"""=== THE TASK ===============================================================

These tests describe a *cached* recommendations endpoint. They FAIL against
the starter code. Make them pass.

Like the idempotency mock, they're marked `xfail(strict=True)`, so:
  * right now they show up as "xfailed" (expected failure),
  * once you implement caching they'll pass, which flips them to "XPASS"
    and reminds you to remove the `xfail` marker.

The interface is: the endpoint should serve the same response faster the
second time it's called with the same user_id. The `cached` field in the
response lets you observe this.

The caching *tradeoffs* — TTL, invalidation, where to store — are all
yours to decide and defend. These tests only assert observable behavior.
============================================================================="""

import time

import pytest

XFAIL = "strict=True: delete this marker once caching works"


@pytest.mark.xfail(reason=XFAIL, strict=True)
def test_second_request_is_faster(client):
    """Cached request should be significantly faster."""
    user_id = "user_0"

    # First call — cache miss, slow
    start = time.time()
    res1 = client.get(f"/recommendations?user_id={user_id}")
    t1 = time.time() - start
    assert res1.status_code == 200
    data1 = res1.json()

    # Second call — cache hit, fast
    start = time.time()
    res2 = client.get(f"/recommendations?user_id={user_id}")
    t2 = time.time() - start
    assert res2.status_code == 200
    data2 = res2.json()

    # Cached call should be at least 2× faster
    assert t2 < t1 / 2, f"cached ({t2:.3f}s) was not faster than uncached ({t1:.3f}s)"

    # Same content
    assert data1["products"] == data2["products"]


@pytest.mark.xfail(reason=XFAIL, strict=True)
def test_cached_field_is_set(client):
    """The response should indicate whether it was cached."""
    user_id = "user_1"

    # First call
    res1 = client.get(f"/recommendations?user_id={user_id}")
    assert res1.json()["cached"] is False

    # Second call
    res2 = client.get(f"/recommendations?user_id={user_id}")
    assert res2.json()["cached"] is True


@pytest.mark.xfail(reason=XFAIL, strict=True)
def test_different_users_dont_share_cache(client):
    """Cache must be per-user, not global."""
    res1 = client.get("/recommendations?user_id=user_0")
    data1 = res1.json()

    res2 = client.get("/recommendations?user_id=user_1")
    data2 = res2.json()

    # Different users should get different recommendations
    assert data1["products"] != data2["products"]

    # Both should be uncached (first requests)
    assert data1["cached"] is False
    assert data2["cached"] is False

    # Second request for user_0 should be cached
    res1b = client.get("/recommendations?user_id=user_0")
    assert res1b.json()["cached"] is True


@pytest.mark.xfail(reason=XFAIL, strict=True)
def test_limit_parameter_affects_cache_key(client):
    """Different `limit` values must not share a cache entry — the cache key
    has to include every parameter that affects the response, not just the
    user_id."""
    user_id = "user_2"

    res1 = client.get(f"/recommendations?user_id={user_id}&limit=5")
    assert len(res1.json()["products"]) == 5
    assert res1.json()["cached"] is False

    # Same params again -> should be a cache hit.
    res1b = client.get(f"/recommendations?user_id={user_id}&limit=5")
    assert res1b.json()["cached"] is True

    # Different limit -> different cache key -> must NOT reuse the limit=5
    # entry (either as a miss, or worse, returning only 5 products for a
    # limit=10 request).
    res2 = client.get(f"/recommendations?user_id={user_id}&limit=10")
    assert len(res2.json()["products"]) == 10
    assert res2.json()["cached"] is False


@pytest.mark.xfail(reason="STRETCH: " + XFAIL, strict=True)
def test_concurrent_requests_dont_duplicate_work(client):
    """
    Two identical requests at the same time should not both recalculate.
    This is tricky: if both hit a cache miss at the same instant, you have
    a "thundering herd" — both recalculate when only one needs to.

    A robust cache uses a lock or a "in-progress" state so the second request
    waits on the first.

    This test is a stretch goal — implement basic caching first, worry about
    this if you have time.
    """
    import concurrent.futures

    user_id = "user_3"

    def fetch():
        return client.get(f"/recommendations?user_id={user_id}").json()

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: fetch(), range(2)))

    # Both got the same data. NOTE: don't compare the whole dict — in a
    # correctly lock-protected cache, one response is the winner (cached=False)
    # and the other waited and got served from cache (cached=True). That's
    # expected, not a bug.
    assert results[0]["products"] == results[1]["products"]
    # At least one should be "from cache" (not both).
    # In a perfect lock-based impl, the second one waits and is marked cached.
    # In a less perfect impl, both recalculate but then the second overwrites
    # the cache (not ideal, but passes this test).
    cached_count = sum(1 for r in results if r["cached"])
    assert cached_count >= 1
