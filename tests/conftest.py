"""Test fixtures: a fresh, seeded database per test, plus a TestClient."""

import importlib
import os
import tempfile

import pytest


@pytest.fixture()
def client():
    # Point the app at a throwaway DB file for this test, then (re)import the
    # modules so they bind to it.
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.environ["ORDERS_DB"] = path

    import app.db as db
    import app.seed as seed
    import app.main as main
    importlib.reload(db)
    importlib.reload(seed)
    importlib.reload(main)

    from fastapi.testclient import TestClient

    db.init_db()
    seed.seed_if_empty()
    with TestClient(main.app) as c:
        yield c

    os.remove(path)


# A valid order body used across tests.
def order_body():
    return {"customerId": "c1", "items": [{"sku": "COFFEE", "qty": 2}]}
