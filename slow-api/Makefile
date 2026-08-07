.PHONY: up down test test-local install run web

# --- Docker (recommended: zero local setup) ---
up:            ## Build + run backend (:8000) and frontend (:5173)
	docker compose up --build

down:
	docker compose down

test:          ## Run the backend test suite inside the container
	docker compose run --rm app pytest

# --- Local (if you'd rather run without Docker) ---
install:
	pip install -r requirements.txt

run:           ## Backend API on :8000
	uvicorn app.main:app --reload

web:           ## Frontend dev server on :5173 (proxies to :8000)
	cd frontend && npm install && npm run dev

test-local:
	pytest
