# FarmIt

Farm-to-market platform connecting local farmers with buyers.

## Quickstart

1) Create and activate a virtual environment (Windows PowerShell):

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
```

2) Install dependencies:

```powershell
pip install -r requirements.txt
```

3) Configure environment:
- Copy `ENV.sample` to `.env` and fill values (at least `SECRET_KEY`).
- For Supabase Postgres, set `DATABASE_URL`.

4) Initialize database:

```powershell
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

5) Run the dev server:

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000

## API
- `POST /api/auth/register` – Register farmer
- `POST /api/token/` – Obtain JWT
- `GET /api/products/` – List/search products
- `POST /api/products/` – Create product (JWT required)

## Environment
See `ENV.sample` for expected variables.

## Deployment
- Railway: uses `Procfile` and `gunicorn`

This repo aligns with `FarmIT_COMPREHENSIVE.MD`.

