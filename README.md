# GameStore — Full-Stack Django Web Store

> A database-backed online game store with live search, ratings, likes, personalised
> recommendations, a shopping cart with **Stripe (test-mode) checkout**, and a
> role-based staff panel — containerised with **Docker**.

**Tech stack:** Python · Django · JavaScript · HTML/CSS · SQLite · Stripe · Docker · Gunicorn · WhiteNoise

> Course project — Deree, The American College of Greece · ITC 4214 · Summer 2026
> Author: Evangelos Passas

## Features

- **Catalogue & search:** browse by category, full search page, and **live search suggestions** (JSON endpoint).
- **Ratings & likes:** customers rate (1–5) and like games.
- **Recommendations** (`store/recommend.py`):
  - *For you:* games from the categories a user liked or rated 4+, excluding ones they already interacted with.
  - *Similar games:* content-based, same category.
  - Falls back to the most-liked games for new users, so a page always has suggestions.
- **Cart & checkout:** session cart, orders created as `pending`; with Stripe keys set, payment goes through
  **Stripe Checkout (test mode)** and the order is only marked `paid` after the payment is verified server-side.
  Without keys, payment is simulated so the site still runs locally.
- **Role-based access control** (`store/roles.py`):

  | Role | Access |
  |------|--------|
  | Owner (superuser) | Everything, including Django `/admin/` |
  | Employee (`Employees` group) | Custom staff panel — create games, edit/delete **only their own** |
  | Customer | Browse, rate, like, cart, orders, profile |
  | Guest | Browse and search |

- **Security:** Django's ORM (parameterised queries against SQL injection), template auto-escaping and
  CSRF protection (against XSS/CSRF), and secrets read from environment variables.

## Project structure

```
gamestore/   # settings, root URLs
store/       # catalogue, search, ratings/likes, cart, checkout, recommendations, staff panel
accounts/    # registration, login/logout, dashboard, profile
pages/       # about, contact, FAQ
templates/   # shared templates
static/      # CSS / JS
```

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # the Owner account
python manage.py runserver
```

Open http://127.0.0.1:8000/.

## Run with Docker

```bash
docker compose up --build
```

Set these environment variables (e.g. in a `.env` file or your host's stack settings):
`SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, and optionally
`STRIPE_PUBLISHABLE_KEY` / `STRIPE_SECRET_KEY` (test keys).

## Testing payments

Stripe runs in **test mode** — no real money moves. Use Stripe's test card
`4242 4242 4242 4242`, any future expiry date, any CVC, any postcode.
