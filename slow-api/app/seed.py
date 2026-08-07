"""Seed a large, reproducible dataset for the recommendations engine.

Using a fixed random seed ensures every candidate gets the same data and the
same performance characteristics. The data is large enough to make an
un-cached endpoint visibly slow (several hundred ms), so caching is obviously valuable.
"""

import random
from app.db import get_conn

# Fixed seed: every candidate gets identical data
random.seed(42)

# Sizes (tunable via env vars for testing)
import os
NUM_USERS = int(os.environ.get("SEED_USERS", "10000"))
NUM_PRODUCTS = int(os.environ.get("SEED_PRODUCTS", "50000"))
NUM_INTERACTIONS = int(os.environ.get("SEED_INTERACTIONS", "500000"))

CATEGORIES = ["Electronics", "Books", "Clothing", "Home", "Sports", "Beauty"]
ACTIONS = ["view", "add_to_cart", "purchase"]


def seed_if_empty() -> None:
    with get_conn() as conn:
        if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]:
            return  # Already seeded

        print("Seeding database...")

        # Create users
        users = [f"user_{i}" for i in range(NUM_USERS)]
        conn.executemany("INSERT INTO users (id, name) VALUES (?, ?)",
                         [(uid, f"User {uid}") for uid in users])
        print(f"  Seeded {NUM_USERS} users")

        # Create products
        products = [(f"prod_{i}", f"Product {i}", random.choice(CATEGORIES))
                    for i in range(NUM_PRODUCTS)]
        conn.executemany("INSERT INTO products (id, name, category) VALUES (?, ?, ?)",
                         products)
        print(f"  Seeded {NUM_PRODUCTS} products")

        # Create interactions
        # Cluster interactions per user so some users are "active" and have many
        interactions = []
        for _ in range(NUM_INTERACTIONS):
            user = random.choice(users)
            product = random.choice(products)[0]
            action = random.choice(ACTIONS)
            # Use a fake timestamp (just for ordering, not real datetime)
            timestamp = f"2024-01-{random.randint(1,28):02d} {random.randint(0,23):02d}:{random.randint(0,59):02d}"
            interactions.append((user, product, action, timestamp))

        conn.executemany(
            "INSERT INTO interactions (user_id, product_id, action, timestamp) VALUES (?, ?, ?, ?)",
            interactions,
        )
        print(f"  Seeded {NUM_INTERACTIONS} interactions")
        conn.commit()
        print("Done.")
