# Production API Service

[![CI](https://github.com/TheIntrovert-dev/production-api-service/actions/workflows/ci.yml/badge.svg)](https://github.com/TheIntrovert-dev/production-api-service/actions/workflows/ci.yml)

A backend REST API built with **Python, FastAPI, SQLAlchemy 2.x, Alembic, and JWT authentication**.

Repository: https://github.com/TheIntrovert-dev/production-api-service

## Problem Statement

Modern backend services need clean separation between transport, validation, authentication, authorization, and persistence. This repository demonstrates a focused, auditable FastAPI service that implements account registration, Argon2 password hashing, JWT bearer authentication, role-based access control (RBAC), resource ownership enforcement, database migrations, automated tests, and CI quality gates.

## Key Implemented Features

- User registration (`POST /api/v1/auth/register`) with case-insensitive email normalization and `409` duplicate handling (including database `IntegrityError` rollback)
- Login (`POST /api/v1/auth/login`) returning `HS256` JWT bearer tokens with required `exp` and `sub` claims
- Argon2 password hashing via `pwdlib[argon2]` (hashes are excluded from API responses)
- Role-based access control with `admin`, `manager`, and `user` roles (public registration always creates `user`)
- Profile read/update (`GET /api/v1/users/me`, `PATCH /api/v1/users/me`)
- Role-restricted user listing (`GET /api/v1/users`) and admin-only deactivation (`PATCH /api/v1/users/{user_id}/deactivate`)
- Project creation, paginated listing, retrieval, and deletion (`/api/v1/projects`) with owner/admin deletion policy
- Security response headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, and `Cache-Control: no-store` on `/api/` routes)
- Startup validation rejecting insecure secrets, `DEBUG=true`, or wildcard CORS in `production`
- SQLAlchemy 2.x ORM with SQLite foreign-key enforcement (`PRAGMA foreign_keys=ON`) and PostgreSQL support
- Alembic initial migration (`0001_initial`) tested for both `upgrade head` and `downgrade base`
- Interactive OpenAPI documentation (`/docs`, `/redoc`, `/openapi.json`)
- GitHub Actions CI running `pip check`, `ruff check .`, `ruff format --check .`, and `python -m pytest -v`

## Technology Stack

- **Language**: Python 3.11+ (CI runs Python 3.12)
- **Web Framework**: FastAPI, Uvicorn
- **Validation & Settings**: Pydantic v2, pydantic-settings, email-validator
- **Database & Migrations**: SQLAlchemy 2.x, Alembic, SQLite (local default), PostgreSQL (`psycopg[binary]`)
- **Security**: `pwdlib[argon2]`, PyJWT (`HS256`)
- **Quality & Testing**: Pytest, HTTPX, Ruff
- **CI**: GitHub Actions

## Architecture Overview

```mermaid
flowchart LR
    Client["HTTP Client"] --> MW["CORS & Security Headers Middleware"]
    MW --> Router["FastAPI Routers (/api/v1, /health)"]
    Router --> Deps["Auth & RBAC Dependencies (JWT, Roles)"]
    Deps --> Handlers["Endpoint Handlers"]
    Handlers --> ORM["SQLAlchemy 2.x ORM"]
    ORM --> DB[("SQLite (local) / PostgreSQL (deployment)")]
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for boundaries, data model, and authorization rules.

## Project Structure

```text
production-api-service/
├── .github/workflows/ci.yml      # GitHub Actions CI pipeline
├── app/
│   ├── api/
│   │   ├── deps.py               # JWT auth & role dependencies
│   │   └── v1/
│   │       ├── router.py         # /api/v1 router aggregation
│   │       └── endpoints/        # auth.py, users.py, projects.py
│   ├── core/
│   │   ├── config.py             # Pydantic settings & production checks
│   │   └── security.py           # Argon2 hashing & JWT helpers
│   ├── database/
│   │   ├── base.py               # SQLAlchemy DeclarativeBase
│   │   └── session.py            # Engine, SQLite FK pragma, get_db()
│   ├── models/                   # User, UserRole, Project
│   ├── schemas/                  # Pydantic request/response contracts
│   ├── bootstrap.py              # Local create_tables() helper
│   └── main.py                   # FastAPI app, middleware, /health
├── docs/
│   ├── API_REFERENCE.md          # Complete endpoint & schema reference
│   ├── ARCHITECTURE.md           # Architecture & authorization model
│   ├── ENGINEERING_AUDIT.md      # Technical audit findings & statuses
│   ├── REHABILITATION_REPORT.md  # Final rehabilitation summary
│   ├── SECURITY.md               # Security controls & remaining work
│   └── screenshots/README.md     # Manual demonstration capture guide
├── migrations/
│   ├── env.py
│   └── versions/
│       └── 0001_create_users_and_projects.py
├── tests/
│   ├── conftest.py               # Isolated in-memory SQLite fixtures
│   ├── test_auth.py
│   ├── test_database.py
│   ├── test_health.py
│   ├── test_projects.py
│   ├── test_security_and_config.py
│   └── test_users.py
├── .env.example
├── alembic.ini
├── pyproject.toml
└── requirements.txt
```

## Installation

### Windows (PowerShell)

```powershell
git clone https://github.com/TheIntrovert-dev/production-api-service.git
cd production-api-service
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

### Linux / macOS (bash)

```bash
git clone https://github.com/TheIntrovert-dev/production-api-service.git
cd production-api-service
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

## Environment Variable Configuration

Copy `.env.example` to `.env` and replace `SECRET_KEY` with a strong random secret before running outside local development:

| Variable | Default | Notes |
| --- | --- | --- |
| `APP_NAME` | `Production API Service` | API title and `/health` service name |
| `ENVIRONMENT` | `development` | Set to `production` to enforce strict startup checks |
| `DEBUG` | `false` | Must be `false` when `ENVIRONMENT=production` |
| `SECRET_KEY` | `development-only-change-this-secret` | In `production`, must be ≥ 32 chars and not a placeholder |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | JWT expiration window in minutes |
| `DATABASE_URL` | `sqlite:///./app.db` | Use a `postgresql+psycopg://...` URL for PostgreSQL |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Accepts JSON list or comma-separated string; `*` blocked in `production` |

Generate a strong secret key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

## Database Setup and Migrations

Apply the Alembic migrations from a clean database:

```bash
alembic upgrade head
```

For quick local development only, you can alternatively call `create_tables()`:

```bash
python -c "from app.bootstrap import create_tables; create_tables()"
```

Never run destructive migrations (`alembic downgrade`) against production data.

## Starting the Server

```bash
uvicorn app.main:app --reload
```

Open:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
- Health check: `http://127.0.0.1:8000/health`

## API Documentation & Authentication Examples

Full endpoint reference: [docs/API_REFERENCE.md](docs/API_REFERENCE.md).

Register a user:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"developer@example.com","full_name":"Example Developer","password":"A-Strong-Password-123"}'
```

Response (`201 Created`):

```json
{
  "id": 1,
  "email": "developer@example.com",
  "full_name": "Example Developer",
  "role": "user",
  "is_active": true,
  "created_at": "2026-12-26T15:00:00Z"
}
```

Log in and retrieve a JWT bearer token:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"developer@example.com","password":"A-Strong-Password-123"}'
```

Response (`200 OK`):

```json
{
  "access_token": "<REDACTED_JWT_TOKEN>",
  "token_type": "bearer"
}
```

Call a protected endpoint:

```bash
curl http://127.0.0.1:8000/api/v1/users/me \
  -H "Authorization: Bearer <REDACTED_JWT_TOKEN>"
```

Create a project:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/projects \
  -H "Authorization: Bearer <REDACTED_JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Portfolio API","description":"A backend engineering project"}'
```

List projects:

```bash
curl "http://127.0.0.1:8000/api/v1/projects?skip=0&limit=20" \
  -H "Authorization: Bearer <REDACTED_JWT_TOKEN>"
```

### API Endpoint Summary

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| `GET` | `/health` | Public | Service health check |
| `POST` | `/api/v1/auth/register` | Public | Register a new `user` account |
| `POST` | `/api/v1/auth/login` | Public | Authenticate and receive JWT |
| `GET` | `/api/v1/users/me` | Bearer | Read current user profile |
| `PATCH` | `/api/v1/users/me` | Bearer | Update current user `full_name` |
| `GET` | `/api/v1/users` | `admin` / `manager` | List users (paginated) |
| `PATCH` | `/api/v1/users/{user_id}/deactivate` | `admin` | Deactivate a user account |
| `POST` | `/api/v1/projects` | Bearer | Create a project |
| `GET` | `/api/v1/projects` | Bearer | List visible projects (paginated) |
| `GET` | `/api/v1/projects/{project_id}` | Bearer | Read project (`404` if unauthorized user) |
| `DELETE` | `/api/v1/projects/{project_id}` | Owner / `admin` | Delete project (`404` if unauthorized) |

### Error Response Examples

`401 Unauthorized`:
```json
{"detail": "Could not validate credentials"}
```

`403 Forbidden`:
```json
{"detail": "Insufficient permissions"}
```

`404 Not Found`:
```json
{"detail": "Project not found"}
```

`409 Conflict`:
```json
{"detail": "An account with this email already exists"}
```

## Testing & Code Quality

Run the exact same checks enforced by GitHub Actions:

```bash
python -m pip check
python -m ruff check .
python -m ruff format --check .
python -m pytest -v
```

## Security Considerations

See [docs/SECURITY.md](docs/SECURITY.md) for implemented controls and what must be completed before a production deployment.

Key highlights:
- Passwords hashed with Argon2; hashes are never returned by API schemas.
- `ENVIRONMENT=production` fails startup with missing, weak, or placeholder `SECRET_KEY`, `DEBUG=true`, or wildcard `CORS_ORIGINS`.
- Public registration always creates a `user` role.
- Unauthorized project reads/deletes return `404` to reduce resource enumeration.

## Known Limitations

- No refresh tokens or token revocation list.
- No built-in rate limiting or brute-force lockout (must be enforced at a reverse proxy/API gateway or added).
- No email verification or password reset flow.
- No admin bootstrap/invitation endpoint (admins must be provisioned out of band).
- No `PATCH /api/v1/projects/{project_id}` update endpoint yet.
- Self-deactivation by an admin is not currently prevented.
- `StarletteDeprecationWarning` regarding `httpx` vs `httpx2` is emitted by the installed Starlette version during `TestClient` runs.

## Roadmap

- Add `PATCH /api/v1/projects/{project_id}` with ownership enforcement
- Add refresh-token rotation and revocation store
- Add rate limiting for authentication endpoints
- Add structured request logging with correlation IDs
- Add explicit CLI command for initial admin provisioning
- Add PostgreSQL service container job in GitHub Actions

## License

No license file is currently included in this repository. All rights reserved by the repository author until a license is selected and added.
