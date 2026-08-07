"""Recommendations API.

  === YOUR TASK ===========================================================
  The GET /recommendations endpoint is slow. Each request takes several hundred ms
  because it queries user interactions, joins product data, and scores
  recommendations. In production this endpoint is hit 10-100 times per
  second, often with the same user_id.

  Add caching to make repeated requests fast. You decide:
    - Where to cache (in-process dict, Redis, etc.)
    - How long to keep cache (1 sec? 1 hour? 1 day?)
    - When/if to invalidate

  The tests define "fast" but leave the tradeoffs to you.
  =========================================================================

Notes on the fake data:
  - 10k users, 50k products, 500k interactions
  - Fixed random seed, so every run is identical
  - Suitable for measuring performance consistently
  - Adjust SEED_* env vars to test different data sizes
"""

import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from app.db import get_conn, init_db
from app.models import RecommendationsResponse, ProductRec
from app.seed import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_if_empty()
    yield


app = FastAPI(title="Recommendations API", lifespan=lifespan)


def _compute_recommendations(user_id: str, limit: int = 10) -> tuple[list[ProductRec], float]:
    """
    Compute personalized recommendations for a user.

    This is the expensive operation. It:
      1. Fetches the user's recent interactions (last 1000)
      2. Joins with product metadata
      3. Scores based on product popularity among users with similar interests
      4. Returns top N

    Returns (recommendations, time_taken_seconds).
    """
    start = time.time()

    with get_conn() as conn:
        # Step 1: get user's recent interactions
        user_interactions = conn.execute(
            """
            SELECT DISTINCT product_id FROM interactions
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT 1000
            """,
            (user_id,),
        ).fetchall()

        if not user_interactions:
            elapsed = time.time() - start
            # User has no history; return popular products
            popular = conn.execute(
                """
                SELECT p.id, p.name, p.category, COUNT(i.id) * 0.01 as score
                FROM products p
                LEFT JOIN interactions i ON i.product_id = p.id
                GROUP BY p.id
                ORDER BY score DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            recs = [
                ProductRec(id=r["id"], name=r["name"], category=r["category"], score=r["score"])
                for r in popular
            ]
            return recs, elapsed

        # Step 2: find products similar users interacted with
        user_product_ids = [r["product_id"] for r in user_interactions]
        placeholders = ",".join("?" * len(user_product_ids))

        # Find other users with similar taste
        similar_users = conn.execute(
            f"""
            SELECT DISTINCT user_id FROM interactions
            WHERE product_id IN ({placeholders})
            AND user_id != ?
            LIMIT 500
            """,
            user_product_ids + [user_id],
        ).fetchall()

        similar_user_ids = [r["user_id"] for r in similar_users]

        if not similar_user_ids:
            elapsed = time.time() - start
            recs = [
                ProductRec(id=r["id"], name=r["name"], category=r["category"], score=0.5)
                for r in user_interactions[:limit]
            ]
            return recs, elapsed

        # Step 3: score products based on similar users' interactions
        placeholders_users = ",".join("?" * len(similar_user_ids))
        scored = conn.execute(
            f"""
            SELECT
                p.id, p.name, p.category,
                COUNT(i.id) * 0.01 as score
            FROM products p
            JOIN interactions i ON i.product_id = p.id
            WHERE i.user_id IN ({placeholders_users})
            AND p.id NOT IN ({placeholders})
            GROUP BY p.id
            ORDER BY score DESC
            LIMIT ?
            """,
            similar_user_ids + user_product_ids + [limit],
        ).fetchall()

        recs = [
            ProductRec(id=r["id"], name=r["name"], category=r["category"], score=r["score"])
            for r in scored
        ]

    elapsed = time.time() - start
    return recs, elapsed


@app.get("/recommendations", response_model=RecommendationsResponse)
def get_recommendations(
    user_id: str = Query(..., description="The user to get recommendations for"),
    limit: int = Query(10, ge=1, le=100),
) -> RecommendationsResponse:
    """
    Get personalized recommendations for a user.

    This endpoint is SLOW without caching (several hundred ms per request).
    Your task: make it fast by adding caching. The tradeoffs are yours to make.

    Response includes a `cached` field so you can observe whether the request
    was served from cache — useful for testing and understanding the impact.
    """
    with get_conn() as conn:
        exists = conn.execute("SELECT 1 FROM users WHERE id = ?", (user_id,)).fetchone()
    if exists is None:
        raise HTTPException(status_code=404, detail="user not found")

    recs, elapsed = _compute_recommendations(user_id, limit)

    # Log for observation (you might add this to request logging)
    print(f"[{datetime.now(timezone.utc).isoformat()}] GET /recommendations user_id={user_id} limit={limit} took {elapsed:.3f}s (not cached)")

    return RecommendationsResponse(
        user_id=user_id,
        products=recs,
        cached=False,
    )


@app.get("/users")
def list_users():
    """List all users (for testing/UI purposes)."""
    with get_conn() as conn:
        users = conn.execute("SELECT id, name FROM users LIMIT 100").fetchall()
        return [{"id": r["id"], "name": r["name"]} for r in users]


@app.get("/health")
def health():
    """Health check."""
    return {"status": "ok"}
