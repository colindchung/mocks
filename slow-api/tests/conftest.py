"""Test fixtures: a fresh, seeded database per test."""

import importlib
import os
import tempfile

import pytest


@pytest.fixture()
def client():
    """Provide a test client with a fresh, seeded database."""
    # Use a small seed for tests — faster, still shows the problem
    os.environ["RECS_DB"] = tempfile.mktemp(suffix=".db")
    os.environ["SEED_USERS"] = "100"
    os.environ["SEED_PRODUCTS"] = "1000"
    os.environ["SEED_INTERACTIONS"] = "10000"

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

    os.remove(os.environ["RECS_DB"])
