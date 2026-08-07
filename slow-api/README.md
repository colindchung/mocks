# Recommendations API — take-home / interview starter

A tiny full-stack app: a **FastAPI** backend, a **SQLite** database, and a
**React (Vite)** frontend. There's a working `GET /recommendations` endpoint,
seeded with 10k users, 50k products, and 500k interactions.

You have ~45 minutes. Using AI tools is allowed and encouraged.

## Run it

**With Docker (recommended — nothing to install but Docker):**

```bash
docker compose up --build
# UI:      http://localhost:5173
# API:     http://localhost:8000  (interactive docs at /docs)
```

Both the backend and frontend hot-reload as you edit. First boot seeds the
database (~2s) — subsequent restarts reuse it.

**Or locally, in two terminals** (Python 3.12+ and Node 20+):

```bash
# terminal 1 — backend on :8000
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# terminal 2 — frontend on :5173 (proxies API calls to :8000)
cd frontend
npm install
npm run dev
```

## Run the tests

```bash
make test            # in Docker
# or, locally (with the .venv from above activated)
pytest
```

The `tests/test_baseline.py` suite passes out of the box.
`tests/test_caching.py` is **your task** (see below). Tests run against a
much smaller seed than the live app (100 users / 1k products / 10k
interactions) so they run fast — see `tests/conftest.py`.

## Your task

`GET /recommendations?user_id=...` is **slow**. Every call recomputes
recommendations from scratch — several hundred milliseconds of querying and
scoring — even when the same user is requested repeatedly. In production this
endpoint gets hit 10-100 times a second, often for the same handful of users.

**Make it fast.** You decide:
- Where to cache (in-process, something external, etc.)
- How long an entry stays valid
- Whether/how it gets invalidated

- Reproduce the problem in the UI: pick a user and hit "Get recommendations"
  a few times, or use "Repeat ×5" — watch the latency column.
- The failing tests in `tests/test_caching.py` define "fast enough" and
  "correct enough." They're marked `xfail` today; make them pass, then remove
  the markers.
- The response includes a `cached: bool` field so you (and the tests) can
  observe whether a given request was served from cache.

Things worth thinking about (and talking through):
- what's the cache key — is `user_id` alone enough?
- how do you know an entry is stale, and what happens when it is?
- **two identical requests arriving at the same instant** (the stretch test)
  — do you do the expensive work twice, or does one request wait on the
  other?

### Optional frontend task

None required — the frontend's only job here is to make latency and cache
behavior *observable* (timing, the `cached` badge, a way to fire concurrent
requests). If you have time and want to improve it, it's fair game, but the
grading is on the backend.

## Project layout

```
app/                       # FastAPI backend
  main.py                  #   routes — GET /recommendations lives here (start here)
  db.py                    #   SQLite connection + schema
  models.py                #   request/response schemas
  seed.py                  #   users, products, interactions
tests/
  test_baseline.py         #   happy path (passing)
  test_caching.py          #   the task (failing)
frontend/                  # React + Vite SPA
  src/App.jsx              #   loads users, holds request log
  src/api.js               #   API client (times each request)
  src/components/          #   RequestPanel, Stats, Timeline
```
