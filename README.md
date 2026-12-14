# AM Express – Courier & Parcel Management SaaS

> **Live preview note:** The hosted preview has no PostgreSQL server. If you see a database connection error when running `manage.py`, switch to SQLite by setting in `.env` (or `settings.py`) `DATABASE_URL=sqlite:///db.sqlite3` and ensuring `DATABASES['default']['ENGINE'] = 'django.db.backends.sqlite3'` before running migrations.
**Delivering Trust, Every Mile.**

AM Express is a multi-tenant courier management SaaS built with Django and PostgreSQL. Each courier company registers its own tenant account, manages its staff, riders, senders, receivers, parcels, routes, scans, COD and reports, and pays PKR 6,000 per month for the AM Express Standard Plan.

## Project layout

```
amexpress/            Django project settings & root URLs
accounts/             Custom user model (roles), login, signup
core/                 Tenant, subscriptions, subscription payments, contact messages, public site
courier/              Senders, receivers, staff, riders, branches, hubs, routes, parcels, scans, COD, settlements, returns
api/                  JSON API (fetch/AJAX) with tenant isolation
templates/            Django templates (public site + dashboards)
static/               CSS & JS
tests/                Automated tests
index.html            Static preview front end (runs in the browser with demo data)
```

## Installation (Windows / macOS / Linux)

1. Install Python 3.11+ and PostgreSQL 14+.
2. Create the database:
   ```sql
   CREATE DATABASE amexpress;
   CREATE USER amexpress_user WITH PASSWORD 'change-me';
   GRANT ALL PRIVILEGES ON DATABASE amexpress TO amexpress_user;
   ```
3. Copy `.env.example` to `.env` and fill in the values.
4. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
5. Run migrations:
   ```bash
   python manage.py makemigrations accounts core courier
   python manage.py migrate
   ```
6. Create the Super Admin:
   ```bash
   python manage.py createsuperadmin
   ```
   (Or use `python manage.py createsuperuser` and set the role to `super_admin` in the admin panel.)
7. Start the development server:
   ```bash
   python manage.py runserver
   ```
   Open http://127.0.0.1:8000/

## Testing

```bash
python manage.py test tests
```

Tests cover role permissions, tenant isolation, parcel tracking and scan history, subscription expiry/renewal, payment approval and contact messages.

## Deployment preparation

- Set `DJANGO_DEBUG=False`, a strong `DJANGO_SECRET_KEY` and proper `DJANGO_ALLOWED_HOSTS`.
- Serve with gunicorn behind nginx; collect static files with `python manage.py collectstatic`.
- Use HTTPS (`SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` are enabled automatically when DEBUG is off).

## Payments

JazzCash, EasyPaisa and card payments require merchant credentials. Without them, the platform uses the **manual bank-transfer workflow**: the tenant submits a transfer reference and the Super Admin approves it in the admin dashboard. No payment is marked successful without approval.