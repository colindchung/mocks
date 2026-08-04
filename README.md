# Checkout API — take-home / interview starter

A tiny full-stack checkout app: a **FastAPI** backend, a **SQLite** database,
and a **React (Vite)** frontend. There's a working `POST /orders` endpoint and a
handful of supporting endpoints, all seeded with a coffee catalog and two
customers.

You have ~45 minutes. Using AI tools is allowed and encouraged.

## Run it

**With Docker (recommended — nothing to install but Docker):**

```bash
docker compose up --build
# UI:      http://localhost:5173
# API:     http://localhost:8000  (interactive docs at /docs)
```

Both the backend and frontend hot-reload as you edit.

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

The `tests/test_orders.py` suite passes out of the box.
`tests/test_idempotency.py` is **your task** (see below).

## Your task

`POST /orders` is **not safe to retry**. If a client sends the same request
twice — a network retry, a double-click, an impatient refresh — it creates
**two orders** and **charges the customer twice**.

**Make `POST /orders` idempotent**: a retried request should return the original
result and never charge twice.

- Reproduce the bug in the UI with the **"Send twice"** button (watch the
  `charges` counter outrun `orders`).
- The failing tests in `tests/test_idempotency.py` define "done". They're
  marked `xfail` today; make them pass, then remove the markers.
- The interface is up to you. The tests assume an `Idempotency-Key` header —
  a reasonable default — but you can choose differently and adjust the tests.

Things worth thinking about (and talking through):
- same key + same body → return the original
- same key + a **different** body → conflict, not a silent wrong answer
- key scope and lifetime
- **two identical requests at the same time** (the stretch test) — where's the
  race, and what makes it go away?

### Optional frontend task

If you have time, the React form can help the *client* avoid duplicate submits.
See the `OPTIONAL FRONTEND TASK` note in
`frontend/src/components/OrderForm.jsx`:

1. Auto-generate an `Idempotency-Key` per checkout and **reuse it across
   retries** of the same attempt (rotate it when a new attempt starts).
2. Disable the submit button while a request is in flight.

## Project layout

```
app/                       # FastAPI backend
  main.py                  #   routes — POST /orders lives here (start here)
  db.py                    #   SQLite connection + schema
  models.py                #   request/response schemas
  seed.py                  #   catalog + customers
tests/
  test_orders.py           #   happy path (passing)
  test_idempotency.py      #   the task (failing)
frontend/                  # React + Vite SPA
  src/App.jsx              #   loads data, holds state
  src/api.js               #   API client
  src/components/          #   OrderForm (optional task lives here), Stats, OrderList
```
