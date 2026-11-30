# Safewalk API

## Local setup

From the repository root, create and activate a virtual environment, then install
the development dependencies:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Generate a signing key and place it in `.env` as `SECRET_KEY`:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

The default database is SQLite at `safewalk.db`. Apply schema migrations and run
the API:

```powershell
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

## API routes

| Method | Path | Success |
| --- | --- | --- |
| GET | `/` | 200 |
| POST | `/api/auth/register` | 201 |
| POST | `/api/auth/login` | 200 |
| GET | `/api/auth/me` | 200 |
| POST | `/api/contacts` | 201 |
| GET | `/api/contacts` | 200 |
| GET | `/api/contacts/{contact_id}` | 200 |
| PUT | `/api/contacts/{contact_id}` | 200 |
| DELETE | `/api/contacts/{contact_id}` | 204 |

Authentication and contact routes require a bearer token. Contact records are
visible only to their owner. Walk endpoints are deferred until their data model
and API contract are defined.

Run the test suite with:

```powershell
python -m pytest
```
