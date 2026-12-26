# Architecture

```mermaid
flowchart LR
    Client["HTTP Client"] --> MW["CORS & Security Headers Middleware"]
    MW --> Health["/health"]
    MW --> Router["API Router (/api/v1)"]
    Router --> Deps["Auth & RBAC Dependencies (deps.py)"]
    Deps --> Endpoints["Endpoints (auth, users, projects)"]
    Endpoints --> Schemas["Pydantic v2 Schemas"]
    Endpoints --> ORM["SQLAlchemy 2.x Models"]
    ORM --> Session["Session Lifecycle (session.py)"]
    Session --> DB[("SQLite (local) / PostgreSQL (deployment)")]
```

## Request Flow

1. Client sends an HTTP request to `/health` or a versioned route under `/api/v1`.
2. `CORSMiddleware` and `add_security_headers` middleware apply CORS rules and hardening headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, and `Cache-Control: no-store` on `/api/` routes).
3. Pydantic v2 validates request bodies and query parameters.
4. FastAPI `Annotated[..., Depends(...)]` dependencies validate the JWT bearer token (requiring `exp` and `sub` claims), load the active user from the database, and enforce role checks.
5. Endpoint handlers enforce resource ownership and interact with SQLAlchemy 2.x.
6. Database sessions explicitly roll back on unhandled exceptions and close reliably in `finally`.
7. Pydantic response models (`UserRead`, `ProjectRead`, `TokenResponse`) control which fields are serialized (never exposing `hashed_password`).

## Module Boundaries

- `app/api/`: HTTP routing and authentication/authorization dependency wiring.
- `app/core/`: Environment configuration (`Settings` with production startup validation) and security primitives (Argon2 hashing, JWT encode/decode).
- `app/database/`: SQLAlchemy `DeclarativeBase`, engine (with SQLite `PRAGMA foreign_keys=ON`), and session lifecycle (`get_db`).
- `app/models/`: ORM persistence models (`User`, `UserRole`, `Project`).
- `app/schemas/`: Pydantic request and response contracts.
- `migrations/`: Alembic environment and versioned schema migrations (`0001_initial`).
- `tests/`: Isolated automated tests using in-memory SQLite and temporary migration databases.

## Data Model

- `users`: `id`, `email` (unique, indexed, lowercase), `full_name`, `hashed_password`, `role` (`admin` | `manager` | `user`), `is_active`, `created_at`.
- `projects`: `id`, `name` (indexed), `description` (nullable), `owner_id` (FK → `users.id`, `ON DELETE CASCADE`, indexed), `created_at`.
- Deleting a `User` cascades deletion to their `Project` rows (enforced on both PostgreSQL and SQLite via `PRAGMA foreign_keys=ON`).

## Authorization Matrix

| Action | `user` | `manager` | `admin` |
| --- | --- | --- | --- |
| `POST /api/v1/auth/register` | Public (always creates `user`) | — | — |
| `GET/PATCH /api/v1/users/me` | Own profile | Own profile | Own profile |
| `GET /api/v1/users` | `403` | All (paginated) | All (paginated) |
| `PATCH /api/v1/users/{id}/deactivate` | `403` | `403` | Allowed |
| `POST /api/v1/projects` | Allowed | Allowed | Allowed |
| `GET /api/v1/projects` | Own only | All (paginated) | All (paginated) |
| `GET /api/v1/projects/{id}` | Own only (`404` otherwise) | Any | Any |
| `DELETE /api/v1/projects/{id}` | Own only (`404` otherwise) | Own only (`404` otherwise) | Any |

## Development vs. Deployment

- SQLite (`sqlite:///./app.db`) is the local default.
- PostgreSQL is supported by setting `DATABASE_URL` to a `postgresql+psycopg://...` connection string.
- Schema changes in controlled environments must use reviewed Alembic migrations (`alembic upgrade head`).
