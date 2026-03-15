# Ride Tracker

Django REST API for managing rides, day status, ride requests, and subscriptions.

---

## Prerequisites

- **Python 3.10+**
- (Optional) A **Supabase** project if you want to use PostgreSQL instead of SQLite

---

## Steps to run

### 1. Go to the project directory

```bash
cd /path/to/ride-tracker
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment (optional)

- **Use SQLite (default):** Do nothing. Leave `.env` as is (or leave `SUPABASE_DB_HOST` empty).
- **Use Supabase:** Edit `.env` in the project root and set:

  ```
  SUPABASE_DB_HOST=db.xxxxxxxxxxxx.supabase.co
  SUPABASE_DB_PORT=5432
  SUPABASE_DB_NAME=postgres
  SUPABASE_DB_USER=postgres
  SUPABASE_DB_PASSWORD=your-database-password
  ```

  Get these from **Supabase Dashboard → Project Settings → Database**.

### 5. Create and run migrations

- **Create migration files** (after adding or changing models in `ride` or `person`):

  ```bash
  python manage.py makemigrations
  ```

  Or for specific apps: `python manage.py makemigrations ride person`

- **Apply migrations to the database:**

  ```bash
  python manage.py migrate
  ```

  On a fresh clone, run both once. When you change models, run `makemigrations` then `migrate` again.

### 6. (Optional) Create a superuser for Django admin

```bash
python manage.py createsuperuser
```

Follow the prompts for username, email, and password.

### 7. Start the development server

```bash
python manage.py runserver
```

The API will be at **http://127.0.0.1:8000/**.

---

## Main URLs

| Purpose              | URL |
|----------------------|-----|
| Django admin         | http://127.0.0.1:8000/admin/ |
| Rides (list/create)  | http://127.0.0.1:8000/api/rides/ |
| Ride detail          | http://127.0.0.1:8000/api/rides/<id>/ |
| Ride day status      | http://127.0.0.1:8000/api/ride-day-status/<id>/ |
| Ride requests        | http://127.0.0.1:8000/api/ride-requests/ |
| Ride request approve/reject | http://127.0.0.1:8000/api/ride-requests/<id>/approve/ |
| Ride subscriptions   | http://127.0.0.1:8000/api/ride-subscriptions/ |
| Persons              | http://127.0.0.1:8000/api/persons/ |

---

## Optional: generate RideDayStatus for the month

To pre-create `RideDayStatus` rows for the current month (based on rides and subscriptions):

```bash
python manage.py shell
```

```python
from ride.services import RideDayStatusGenerator, month_date_range

dr = month_date_range()
gen = RideDayStatusGenerator(dr)
gen.generate_for_all_rides()
```

---

## Troubleshooting

- **Database errors with Supabase:** Ensure `.env` has the correct host, user, and password and that your IP is allowed in Supabase (Database → Settings → Connection pooling / Network).
- **Module not found:** Ensure the virtual environment is activated and `pip install -r requirements.txt` was run.
- **Migrations out of sync or model changes not applied:** Run `python manage.py makemigrations` (to generate migration files from model changes), then `python manage.py migrate`.
