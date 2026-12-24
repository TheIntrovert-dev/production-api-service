# Architecture

## Request flow

1. Client sends an HTTP request to a versioned FastAPI route.
2. Pydantic validates incoming data.
3. Authentication dependencies validate JWTs and load the active user.
4. Role checks and ownership rules authorize the operation.
5. Endpoint logic interacts with SQLAlchemy.
6. Response schemas control which fields are returned.

## Boundaries

- `api/`: HTTP routing and dependency wiring.
- `core/`: configuration and security primitives.
- `database/`: SQLAlchemy base, engine and session.
- `models/`: persistence models.
- `schemas/`: request/response contracts.
- `tests/`: API-level automated tests.

## Data model

- User has many Projects.
- Each Project has exactly one owner.
- A normal user can only access their own projects.
- Admins and managers can list all projects; destructive actions remain owner/admin constrained by endpoint policy.

## Development and deployment

SQLite is the zero-setup local default. PostgreSQL is supported by changing `DATABASE_URL`. Production schema changes must use reviewed Alembic migrations.
