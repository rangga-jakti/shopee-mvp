# Shopee MVP - Simple Marketplace Application

Full-stack marketplace demo built with **FastAPI** and **Vanilla JavaScript**.

Live demo: https://shopee-mvp-six.vercel.app/

This is a portfolio demo, not a real shop. Seeded products are labelled
"Demo" and say they are not for sale, and payment is simulated, no real
money moves.

## Features

- JWT authentication with buyer and seller roles, bcrypt password hashing
- Product listing with search, category filter, and sorting
- Seller dashboard with product CRUD
- Shopping cart with cumulative stock checks
- Orders priced on the server from the database, never from the client
- Simulated payment flow and order history
- Honest demo catalogue seeded idempotently on startup

## Tech Stack

- Backend: FastAPI, SQLAlchemy, Pydantic, python-jose, bcrypt
- Database: PostgreSQL via `DATABASE_URL` in production, SQLite locally
- Frontend: HTML5, CSS3, Vanilla JavaScript (Fetch API)

## Database

Set `DATABASE_URL` to a managed PostgreSQL connection string (for example a
free Neon database added from the Vercel dashboard) and data persists across
deploys. `postgres://` and `postgresql://` URLs are normalized automatically.

Without `DATABASE_URL`, the app falls back to SQLite. On Vercel that file
lives in `/tmp`, so data resets when the serverless instance recycles. The
`/health` endpoint reports `persistent_database` honestly.

Demo products seed on startup unless `SEED_DEMO_PRODUCTS=0`. The demo seller
account has a random password that is stored nowhere, so nobody can log in
as it.

## Run Locally

```bash
pip install -r requirements.txt
SECRET_KEY=change-me uvicorn backend.main:app --reload
```

Open http://127.0.0.1:8000. `SECRET_KEY` is required and must come from the
environment, never from code.

## Tests

```bash
SECRET_KEY=test-only-secret python -m unittest discover -s tests -v
```

## Project Structure

```text
shopee-mvp/
|-- backend/
|   |-- models/       # Database models
|   |-- routes/       # API endpoints
|   |-- schemas/      # Pydantic schemas
|   |-- utils/        # Auth and dependencies
|   |-- database.py   # Engine, DATABASE_URL handling, init
|   |-- seed.py       # Honest demo catalogue
|   `-- main.py
|-- frontend/         # HTML, CSS, JS frontend
|-- tests/
|-- main.py           # Vercel entrypoint
`-- api/index.py      # Vercel entrypoint
```
