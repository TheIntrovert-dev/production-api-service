# Production API Service

A backend engineering portfolio project built with **Python, FastAPI, SQLAlchemy, PostgreSQL, JWT authentication and automated tests**.

It demonstrates account registration, secure password hashing, token-based authentication, role-aware user administration, project ownership enforcement, database persistence, API documentation and CI.

## Features

- User registration and login
- Argon2 password hashing
- JWT bearer authentication
- Admin, manager and user roles
- Protected user endpoints
- Project CRUD with ownership checks
- Pagination
- SQLAlchemy 2.x models
- Alembic migration configuration
- Pytest API tests
- GitHub Actions CI
- Interactive OpenAPI documentation

## Requirements

- Python 3.11+
- Git
- PostgreSQL 15+ for a PostgreSQL deployment

SQLite is configured as the local default so the project can be started without installing a database server. Set `DATABASE_URL` to a PostgreSQL connection string when you are ready.

## Quick start (Windows PowerShell)

```powershell
git clone <YOUR-REPOSITORY-URL>
cd production-api-service
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and replace `SECRET_KEY` with a long random value before exposing the service beyond local development.

Create the local development database tables:

```powershell
python -c "from app.bootstrap import create_tables; create_tables()"
```

Run the API:

```powershell
uvicorn app.main:app --reload
```

Open:
- API docs: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health: http://127.0.0.1:8000/health

For full endpoint contracts, roles, and schemas, see [docs/api.md](docs/api.md).

## Run tests

```powershell
pytest -v
ruff check app tests migrations
```

## First API workflow

1. `POST /api/v1/auth/register` — create a user.
2. `POST /api/v1/auth/login` — receive a bearer token.
3. Click **Authorize** in Swagger UI and enter the token.
4. `GET /api/v1/users/me` — retrieve the authenticated profile.
5. `POST /api/v1/projects` — create a project.
6. `GET /api/v1/projects` — list projects visible to the current user.

Example registration body:

```json
{
  "email": "developer@example.com",
  "full_name": "Example Developer",
  "password": "A-Strong-Password-123"
}
```

## Database migrations

The Alembic environment is configured. For a real deployment, create and review migrations rather than relying on `create_all`.

```powershell
alembic revision --autogenerate -m "create users and projects"
alembic upgrade head
```

## Important security notes

This is a learning and portfolio foundation, not a security-audited production service. Before production use, add and verify:
- Secret management and key rotation
- Refresh-token rotation and revocation
- Login throttling and account lockout policy
- Email verification and password reset
- Explicit admin provisioning (public registration never grants admin)
- Audit logs for privileged actions
- Database migration review and backup/restore procedures
- HTTPS and restrictive CORS configuration
- More granular manager permissions
- Security testing and dependency scanning

The first registered user is deliberately assigned the ordinary `user` role. Do not change this to public admin registration.

## Architecture

```text
HTTP Client
    |
    v
FastAPI routers (/api/v1)
    |
    +--> Authentication / authorization dependencies
    |
    +--> Endpoint handlers
              |
              v
         SQLAlchemy ORM
              |
              v
       SQLite (local) / PostgreSQL (deployment)
```

## Project status

Initial implementation scaffold. Run the tests locally and review the security notes before describing this as production-ready.
