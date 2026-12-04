# Handa Ka Ba

A home emergency preparedness system that helps Filipino households keep their emergency kits (go-bags) complete and up to date.

**CSIT327 - Information Management 2 | Section G05**
Developed by Karl Augustus V. Manzalinto

---

## Deployment Link

**Live site:** https://handakaba.onrender.com

**GitHub repository:** https://github.com/KarlManzalinto/HandaKaBa-Manzalinto-Karl-G05

> The site runs on Render's free tier, so the first page load after a period of inactivity can take up to about a minute while the server wakes up.

---

## Test Accounts

Use these accounts to try the deployed system. These are test passwords only.

| Role | Username | Password |
|---|---|---|
| Administrator | `admin_test` | `AdminTest@12345` |
| Household User | `household_test` | `HouseTest@12345` |
| Household User | `household2_test` | `HouseTest@12345` |

`household_test` already has a sample go-bag (including one expired item and items expiring soon) so the core feature can be demonstrated right away. `household2_test` starts empty and shows that each household only sees its own items.

---

## About the Project

Many households pack an emergency kit once and then forget about it, so food, water, and medicine expire or run low before a typhoon or earthquake. Handa Ka Ba lets each household track what is inside their go-bag, how much they have, and when each item expires.

---

## Standard Features (Project Development 1)

- Account Registration
- Login / Logout
- Role-Based User Dashboard
- User Profile (view and edit)

---

## Core Feature: Go-Bag Inventory (Project Development 2)

A full vertical slice from the database to the user interface.

| Feature | Description |
|---|---|
| Add items | Log each item with category, name, quantity, unit, expiry date, and notes |
| View, search, and filter | Search items and filter by category or expiry status |
| Edit items | Update quantities or expiry dates |
| Delete items | Remove items after a confirmation page |
| Expiry tracking | Each item shows Good, Expiring in 30 days, Expired, or No expiry |
| Readiness dashboard | Readiness score, items expiring soon, a needs-attention list, and a household-size checklist |
| Admin overview | Admins can view all households' items, delete inappropriate entries, and see overall totals |

### Validation Rules

- Category, item name, quantity, and unit are required
- Quantity must be between 1 and 9,999
- Expiry dates cannot be in the past for new items
- No duplicate items in the same category
- Each item is linked to its owner, and users can only see and edit their own items

### Starter Categories

Drinking water, Ready-to-eat food, Medicine and first aid, Flashlight and batteries, and IDs and documents. These are added automatically when you run the migrations.

---

## Hardening (Project Development 3)

- Database-level constraints (unique item per owner and category, quantity limits) in addition to form validation
- Role-based access control: household users cannot open admin pages or other households' items
- CSRF protection on all forms
- Secure cookie and security header settings (HttpOnly, SameSite, no-sniff, referrer policy, clickjacking protection)
- Custom 400, 403, 403 (CSRF), 404, and 500 error pages
- Automated tests for accounts, inventory, and settings

---

## User Roles

| Role | Access |
|---|---|
| Household User | Add, view, search, edit, and delete their own items, and track readiness on their dashboard |
| Administrator | View all households' inventory, delete inappropriate items, and see totals on the admin dashboard |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 5.2 (Python 3.12) |
| Database | PostgreSQL (Supabase) |
| Frontend | Django Templates and CSS |
| Production server | Gunicorn |
| Static files | WhiteNoise |
| Hosting | Render (Web Service) |

---

## Deployment Steps

These are the steps followed to deploy the system online.

### 1. Prepare the code (branch `deploy/production-settings`)

1. Added `gunicorn` and `whitenoise` to `requirements.txt`.
2. Added WhiteNoise to `MIDDLEWARE` right after `SecurityMiddleware`.
3. Set `STATIC_ROOT = BASE_DIR / "staticfiles"` and configured WhiteNoise static file storage.
4. Added `CSRF_TRUSTED_ORIGINS`, read from an environment variable.
5. Kept `DEBUG`, `SECRET_KEY`, `ALLOWED_HOSTS`, and database credentials in environment variables only (nothing secret is in the code).
6. Added a `seed_demo` management command that creates the test accounts and sample data.
7. Added `staticfiles/` to `.gitignore`.
8. Opened a pull request from `deploy/production-settings` into `develop`, then from `develop` into `main`.

### 2. Set up the hosted database (Supabase)

1. Created a Supabase project (PostgreSQL).
2. Copied the **Session pooler** connection string (the direct connection does not work on IPv4-only networks and on Render's free tier).
3. Ran the migrations against the hosted database:
   ```bash
   python manage.py migrate
   ```
4. Created the test accounts and sample data:
   ```bash
   python manage.py seed_demo
   ```

### 3. Deploy on Render

1. Created a new **Web Service** on Render connected to this GitHub repository.
2. Settings:

   | Setting | Value |
   |---|---|
   | Branch | `main` |
   | Build Command | `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate` |
   | Start Command | `gunicorn handakaba.wsgi:application` |
   | Instance Type | Free |

3. Set these environment variables on Render:

   | Variable | Value |
   |---|---|
   | `DJANGO_SECRET_KEY` | a long random secret (not stored in the repository) |
   | `DJANGO_DEBUG` | `False` |
   | `DJANGO_HTTPS` | `True` |
   | `DJANGO_ALLOWED_HOSTS` | `handakaba.onrender.com` |
   | `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://handakaba.onrender.com` |
   | `DATABASE_URL` | Supabase Session pooler connection string |
   | `PYTHON_VERSION` | `3.12.3` |

4. Deployed, then verified the live site over HTTPS: login for each role, the core feature, static files, and the custom 404 page.

---

## Running Locally

1. Clone the repository
   ```bash
   git clone https://github.com/KarlManzalinto/HandaKaBa-Manzalinto-Karl-G05.git
   cd HandaKaBa-Manzalinto-Karl-G05
   ```
2. Create and activate a virtual environment
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
   On Mac/Linux, use `source venv/bin/activate`.
3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
4. Set up environment variables
   ```bash
   copy .env.example .env
   ```
   Open `.env` and add your Supabase `DATABASE_URL`. Never commit `.env`.
5. Create the database tables
   ```bash
   python manage.py migrate
   ```
6. (Optional) Create the demo accounts and sample data
   ```bash
   python manage.py seed_demo
   ```
7. (Optional) Create your own admin account (superusers automatically get the Administrator role)
   ```bash
   python manage.py createsuperuser
   ```
8. Run the server
   ```bash
   python manage.py runserver
   ```
   Open http://127.0.0.1:8000/.

---

## Running Tests

```bash
python manage.py test
```

Your database user must be allowed to create a test database. To run the tests on an in-memory SQLite database instead, set `DJANGO_TEST_SQLITE=True`.

---

## Project Structure

```
HandaKaBa-Manzalinto-Karl-G05/
├── accounts/      Registration, login, profiles, dashboards
├── inventory/     Go-bag inventory core feature (includes the seed_demo command)
├── templates/     Base layout, dashboards, and error pages
├── handakaba/     Settings, URLs, WSGI
├── static/        CSS
├── docs/          Project reports and the Final SRS
├── requirements.txt
└── manage.py
```

---

## Documents

The `docs/` folder contains the Project Development reports and the Final SRS.
