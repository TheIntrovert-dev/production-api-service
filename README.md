# Production API Service

A REST API built with **Python, FastAPI and SQLAlchemy**, featuring JWT authentication, role-based access control, project ownership enforcement, database migrations, PostgreSQL persistence and automated testing.

[![CI](https://github.com/TheIntrovert-dev/production-api-service/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TheIntrovert-dev/production-api-service/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.x-red)
![Database](https://img.shields.io/badge/Database-PostgreSQL-336791)
![Testing](https://img.shields.io/badge/Testing-Pytest-blue)

---

## Live Demo

**The application is deployed and available for independent testing.**

| Resource | Link |
|---|---|
| Live API Homepage | [Open Application](https://production-api-service-76wc.onrender.com/) |
| Interactive Swagger Documentation | [Test the API](https://production-api-service-76wc.onrender.com/docs) |
| ReDoc Documentation | [View API Documentation](https://production-api-service-76wc.onrender.com/redoc) |
| Health Check | [Check API Status](https://production-api-service-76wc.onrender.com/health) |

**For employers and technical reviewers:** You can register your own test account, authenticate, and test the protected endpoints directly through Swagger UI without installing the application.

Start with the [Live API Testing Guide](docs/TESTING_GUIDE.md).

The application is hosted on Render and uses Neon PostgreSQL for remote database persistence. The hosting instance may take some time to respond after a period of inactivity.

---

## Overview

Production API Service is a backend application that provides account management, authentication, authorization and project management through a versioned REST API.

The application demonstrates practical backend engineering concepts, including:

- RESTful API development and endpoint organization.
- Secure user authentication and authorization.
- Password hashing and JWT validation.
- Role-based access control.
- User-owned resource management.
- Database modeling and persistence.
- Database schema versioning with Alembic.
- Request validation and error handling.
- Automated testing and code quality checks.
- Deployment of a backend API to a public hosting platform.

The application separates API routing, request validation, security dependencies, database operations and application configuration.

---

## Features

### Authentication and Account Management

- User registration with email normalization.
- User login with JWT bearer token generation.
- Argon2 password hashing using `pwdlib`.
- JWT validation with required expiration and subject claims.
- Current-user profile retrieval and updates.
- Account activation status checks.
- Duplicate email detection and conflict handling.

### Authorization and Access Control

The application supports three user roles:

| Role | Access |
|---|---|
| `user` | Manage own profile and projects |
| `manager` | Access administrative user listing and view all projects |
| `admin` | Administrative user access, account deactivation and project management permissions |

Public registration always creates an ordinary `user` account. Administrative roles cannot be assigned through the public registration endpoint.

Project ownership is enforced on resource retrieval and deletion. Unauthorized project access returns `404 Not Found`.

### Project Management

- Create projects.
- Retrieve individual projects.
- List projects with pagination.
- Enforce project ownership.
- Delete projects according to ownership and administrator permissions.

### Database Management

- SQLAlchemy 2.x ORM.
- SQLite configuration for local development.
- PostgreSQL connection configuration.
- Neon PostgreSQL for the deployed application.
- Alembic database migrations.
- SQLite foreign-key enforcement.
- Database transaction rollback handling.

### Application Security

- Argon2 password hashing.
- JWT expiration and subject validation.
- Production configuration checks.
- Security response headers.
- Restricted CORS configuration in production.
- Request data validation.
- Protection against unauthorized resource access.
- Prevention of administrative role assignment through public registration.

### Testing and Code Quality

- Pytest automated test suite.
- Isolated SQLite test database.
- Authentication and authorization tests.
- Database integrity and migration tests.
- Ruff linting.
- Ruff formatting checks.
- Dependency consistency checks.
- GitHub Actions continuous integration.

---

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.11+ |
| API Framework | FastAPI |
| ASGI Server | Uvicorn |
| Data Validation | Pydantic v2 |
| Configuration | pydantic-settings |
| ORM | SQLAlchemy 2.x |
| Database Migrations | Alembic |
| Local Database | SQLite |
| Deployed Database | Neon PostgreSQL |
| Password Hashing | Argon2 via pwdlib |
| Authentication | JWT / PyJWT |
| Testing | Pytest |
| HTTP Testing | HTTPX |
| Linting | Ruff |
| Hosting | Render |
| CI/CD | GitHub Actions |

---

## Architecture

The application follows a layered backend architecture.

```mermaid
flowchart TD
    Client["HTTP Client"]
    Middleware["CORS and Security Middleware"]
    Router["FastAPI API Routers"]
    Auth["Authentication and RBAC Dependencies"]
    Endpoints["API Endpoint Handlers"]
    Schemas["Pydantic Schemas"]
    Database["SQLAlchemy ORM"]
    Storage[("SQLite / Neon PostgreSQL")]

    Client --> Middleware
    Middleware --> Router
    Router --> Auth
    Auth --> Endpoints
    Endpoints --> Schemas
    Endpoints --> Database
    Database --> Storage
```

### Architectural Responsibilities

**API Layer**

Handles HTTP requests, routes, response codes and endpoint organization.

**Security Layer**

Handles password hashing, JWT operations, authentication and role-based access dependencies.

**Schema Layer**

Validates incoming request data and defines API response contracts.

**Database Layer**

Manages SQLAlchemy models, database sessions and persistence.

**Migration Layer**

Maintains database schema changes through Alembic.

See [Architecture Documentation](docs/ARCHITECTURE.md).

---

## Project Structure

```text
production-api-service/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── app/
│   ├── api/
│   │   ├── deps.py
│   │   └── v1/
│   │       ├── router.py
│   │       └── endpoints/
│   │           ├── auth.py
│   │           ├── users.py
│   │           └── projects.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   │
│   ├── database/
│   │   ├── base.py
│   │   └── session.py
│   │
│   ├── models/
│   ├── schemas/
│   ├── bootstrap.py
│   └── main.py
│
├── docs/
│   ├── API_REFERENCE.md
│   ├── ARCHITECTURE.md
│   ├── ENGINEERING_AUDIT.md
│   ├── REHABILITATION_REPORT.md
│   ├── SECURITY.md
│   ├── TESTING_GUIDE.md
│   └── screenshots/
│
├── migrations/
│   ├── env.py
│   └── versions/
│
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_database.py
│   ├── test_health.py
│   ├── test_projects.py
│   ├── test_security_and_config.py
│   └── test_users.py
│
├── .env.example
├── .gitignore
├── alembic.ini
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

## Requirements

Before running the application, install:

- Python 3.11 or later.
- Git.
- pip.
- A terminal or command prompt.

SQLite is used by default, so a separate database server is not required for local development.

---

## Installation

### Windows (PowerShell)

Clone the repository:

```powershell
git clone https://github.com/TheIntrovert-dev/production-api-service.git
cd production-api-service
```

Create a virtual environment:

```powershell
py -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Upgrade pip and install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

### Linux / macOS

```bash
git clone https://github.com/TheIntrovert-dev/production-api-service.git
cd production-api-service

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt

cp .env.example .env
```

---

## Environment Configuration

The application uses environment variables for configuration.

Edit your `.env` file:

```env
APP_NAME=Production API Service
ENVIRONMENT=development
DEBUG=true
SECRET_KEY=replace-this-with-a-long-random-secret
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=sqlite:///./app.db
CORS_ORIGINS=["http://localhost:3000","http://localhost:8000"]
```

### Configuration Reference

| Variable | Description |
|---|---|
| `APP_NAME` | Application name |
| `ENVIRONMENT` | Execution environment |
| `DEBUG` | Debug configuration |
| `SECRET_KEY` | JWT signing secret |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime |
| `DATABASE_URL` | Database connection URL |
| `CORS_ORIGINS` | Permitted cross-origin origins |

Generate a random secret key:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Use the generated value for `SECRET_KEY`.

Never commit your `.env` file or expose your database credentials and signing secrets.

### Production Configuration

When `ENVIRONMENT=production`, the application validates its configuration at startup.

Production settings reject:

- Missing, weak or placeholder secret keys.
- `DEBUG=true`.
- Wildcard CORS configuration.

A production deployment must use a strong secret, HTTPS, appropriately restricted CORS and a properly managed database connection.

---

## Database Setup

The application uses SQLite by default for local development.

Apply database migrations:

```powershell
alembic upgrade head
```

This applies the latest available migration.

The initial migration creates the database structures required for users and projects.

For local development only, the application also provides a table-creation helper:

```powershell
python -c "from app.bootstrap import create_tables; create_tables()"
```

Alembic should be used to manage schema changes.

### PostgreSQL Configuration

The application includes PostgreSQL connection support through `psycopg`.

Example connection URL:

```env
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/production_api
```

Configure the database credentials for your own PostgreSQL instance before running migrations.

### Live Database Persistence Verification

A persistence test was performed against the deployed application.

A project was created through the live API:

```json
{
  "name": "Database Persistence Test",
  "description": "Verifying Neon PostgreSQL persistence."
}
```

The API returned a successful `201 Created` response.

The corresponding record was then queried directly in Neon PostgreSQL.

| Field | Verified Value |
|---|---|
| Project ID | 2 |
| Project Name | Database Persistence Test |
| Owner ID | 1 |
| Description | Verifying Neon PostgreSQL persistence. |

This confirms that the deployed API successfully wrote the project record to the remote PostgreSQL database.

**Verification distinction:** Live Neon PostgreSQL write persistence has been independently verified. The automated test suite uses SQLite; dedicated PostgreSQL integration tests in CI remain future work.

Database credentials are private and are not included in this repository.

---

## Running the Application

Start the development server:

```powershell
uvicorn app.main:app --reload
```

The application will be available at:

```text
http://127.0.0.1:8000
```

### Local API Documentation

| Resource | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI JSON | http://127.0.0.1:8000/openapi.json |
| Health Check | http://127.0.0.1:8000/health |

---

## API Reference

All application endpoints use the `/api/v1` prefix.

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| GET | `/health` | Public | Health check |
| POST | `/api/v1/auth/register` | Public | Register an account |
| POST | `/api/v1/auth/login` | Public | Authenticate a user |
| GET | `/api/v1/users/me` | Bearer | Retrieve current profile |
| PATCH | `/api/v1/users/me` | Bearer | Update current profile |
| GET | `/api/v1/users` | Admin / Manager | List users |
| PATCH | `/api/v1/users/{user_id}/deactivate` | Admin | Deactivate an account |
| POST | `/api/v1/projects` | Bearer | Create a project |
| GET | `/api/v1/projects` | Bearer | List projects |
| GET | `/api/v1/projects/{project_id}` | Bearer | Retrieve a project |
| DELETE | `/api/v1/projects/{project_id}` | Owner / Admin | Delete a project |

Pagination is supported on user and project listing endpoints through the `skip` and `limit` query parameters.

Default values are `skip=0` and `limit=20`. The maximum supported limit is 100.

For detailed request and response documentation, see [API Reference](docs/API_REFERENCE.md).

---

## API Usage Examples

The following examples use `curl.exe` and can be run from Windows PowerShell.

### 1. Register a User

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/v1/auth/register" -H "Content-Type: application/json" -d "{\"email\":\"developer@example.com\",\"full_name\":\"Example Developer\",\"password\":\"A-Strong-Password-123\"}"
```

Example response:

```json
{
  "id": 1,
  "email": "developer@example.com",
  "full_name": "Example Developer",
  "role": "user",
  "is_active": true
}
```

Public registration assigns the `user` role automatically.

### 2. Log In

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/v1/auth/login" -H "Content-Type: application/json" -d "{\"email\":\"developer@example.com\",\"password\":\"A-Strong-Password-123\"}"
```

Example response:

```json
{
  "access_token": "<YOUR_JWT_ACCESS_TOKEN>",
  "token_type": "bearer"
}
```

The token is required to access protected endpoints.

### 3. Retrieve the Current User's Profile

Replace the token placeholder with the access token returned by the login endpoint.

```powershell
curl.exe "http://127.0.0.1:8000/api/v1/users/me" -H "Authorization: Bearer <YOUR_JWT_ACCESS_TOKEN>"
```

### 4. Update the Current User's Profile

```powershell
curl.exe -X PATCH "http://127.0.0.1:8000/api/v1/users/me" -H "Authorization: Bearer <YOUR_JWT_ACCESS_TOKEN>" -H "Content-Type: application/json" -d "{\"full_name\":\"Updated Developer\"}"
```

### 5. Create a Project

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/v1/projects" -H "Authorization: Bearer <YOUR_JWT_ACCESS_TOKEN>" -H "Content-Type: application/json" -d "{\"name\":\"Portfolio API\",\"description\":\"A backend engineering project\"}"
```

### 6. List Projects

```powershell
curl.exe "http://127.0.0.1:8000/api/v1/projects?skip=0&limit=20" -H "Authorization: Bearer <YOUR_JWT_ACCESS_TOKEN>"
```

---

## Test the Live API

Employers and technical reviewers can test the deployed application directly through Swagger without installing additional software.

**Step 1 — Open Swagger**

[Open Live Swagger UI](https://production-api-service-76wc.onrender.com/docs)

**Step 2 — Check API Availability**

Execute:

`GET /health`

Expected response: `200 OK`.

**Step 3 — Register an Account**

Execute:

`POST /api/v1/auth/register`

Example request:

```json
{
  "email": "your-test-email@example.com",
  "full_name": "API Test User",
  "password": "Your-Unique-Test-Password!"
}
```

Use your own email address and a unique password.

**Step 4 — Log In**

Execute:

`POST /api/v1/auth/login`

Submit the credentials used during registration.

A successful response contains an access token.

**Step 5 — Authorize Swagger**

Click the Swagger `Authorize` button and enter the access token using the format requested by the interface.

Do not share or publish your token.

**Step 6 — Retrieve Your Profile**

Execute:

`GET /api/v1/users/me`

Expected response: `200 OK`.

**Step 7 — Create a Project**

Execute:

`POST /api/v1/projects`

Example request:

```json
{
  "name": "API Testing Project",
  "description": "A project created during the public API demonstration."
}
```

Expected response: `201 Created`.

**Step 8 — Retrieve Projects**

Execute:

`GET /api/v1/projects`

Confirm that your newly created project appears in the response.

You can also retrieve an individual project through:

`GET /api/v1/projects/{project_id}`

Replace `{project_id}` with the ID returned during project creation.

For the complete walkthrough, see [docs/TESTING_GUIDE.md](docs/TESTING_GUIDE.md).

---

## Error Handling

The API uses standard HTTP status codes to communicate request outcomes.

| Status | Meaning |
|---|---|
| `200 OK` | Request completed successfully |
| `201 Created` | Resource created successfully |
| `204 No Content` | Request completed without a response body |
| `401 Unauthorized` | Missing or invalid authentication credentials |
| `403 Forbidden` | Authenticated user lacks the required permission |
| `404 Not Found` | Requested resource does not exist or is not accessible |
| `409 Conflict` | Resource conflicts with existing data |
| `422 Unprocessable Entity` | Request validation failed |
| `500 Internal Server Error` | Unexpected server-side failure |

---

## Security

Security controls implemented in the application include:

- Argon2 password hashing.
- JWT bearer authentication using HS256.
- Required JWT expiration and subject claims.
- Role-based authorization dependencies.
- Production startup configuration validation.
- Security response headers.
- Protected user and project resources.
- Database transaction rollback handling.
- Prevention of administrative role assignment through public registration.

The application applies the following response headers:

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Cache-Control: no-store` on `/api/` routes.

For the detailed security assessment and remaining risks, see [Security Documentation](docs/SECURITY.md).

---

## Testing

Activate the virtual environment and run:

```powershell
python -m pytest -q
```

For detailed test output:

```powershell
python -m pytest -v
```

The test suite covers authentication, authorization, user operations, project ownership, database behavior, validation, security configuration and migration behavior.

---

## Code Quality

Run the dependency consistency check:

```powershell
python -m pip check
```

Run Ruff linting:

```powershell
python -m ruff check .
```

Check code formatting:

```powershell
python -m ruff format --check .
```

Apply formatting when necessary:

```powershell
python -m ruff format .
```

---

## Continuous Integration

GitHub Actions is configured to run automated quality checks on repository pushes and pull requests.

The workflow includes:

1. Python environment setup.
2. Dependency installation.
3. Dependency consistency verification.
4. Ruff linting.
5. Ruff formatting verification.
6. Automated tests.

Workflow configuration:

`.github/workflows/ci.yml`

[View GitHub Actions Workflow Runs](https://github.com/TheIntrovert-dev/production-api-service/actions).

The CI badge at the top reflects the workflow status reported by GitHub.

---

## Known Limitations

The following capabilities are not currently implemented:

- Refresh-token rotation and revocation.
- Authentication rate limiting.
- Brute-force login protection and account lockout.
- Email verification.
- Password reset functionality.
- An administrative account bootstrap or invitation endpoint.
- Project update endpoint (`PATCH /api/v1/projects/{project_id}`).
- Prevention of administrator self-deactivation.
- Structured audit logging.
- Dedicated PostgreSQL integration tests in CI.

The automated tests use SQLite. PostgreSQL support is configured and the deployed Neon write operation has been verified, but dedicated PostgreSQL integration testing remains future work.

These limitations are documented as outstanding engineering improvements rather than being presented as completed functionality.

---

## Engineering Documentation

Additional technical documentation is available in the `docs/` directory.

| Document | Description |
|---|---|
| [Testing Guide](docs/TESTING_GUIDE.md) | Instructions for testing the live API |
| [API Reference](docs/API_REFERENCE.md) | Endpoints, request schemas and responses |
| [Architecture](docs/ARCHITECTURE.md) | Application structure and architecture |
| [Security](docs/SECURITY.md) | Security controls and outstanding risks |
| [Engineering Audit](docs/ENGINEERING_AUDIT.md) | Repository audit findings |
| [Rehabilitation Report](docs/REHABILITATION_REPORT.md) | Implemented corrections and verification results |

---

## Roadmap

Planned improvements include:

- Project update operations with ownership enforcement.
- Refresh-token rotation and revocation.
- Login rate limiting and abuse protection.
- Password recovery and email verification.
- Explicit administrator provisioning.
- Audit logging and request correlation IDs.
- PostgreSQL integration tests in CI.
- Deployment monitoring and operational improvements.
- Additional API demonstration screenshots.

---

## License

No license file is currently included in this repository. All rights remain with the copyright holder unless a license is added.

---

## Author and Repository

**GitHub:** [TheIntrovert-dev](https://github.com/TheIntrovert-dev)

**Project Repository:** [Production API Service](https://github.com/TheIntrovert-dev/production-api-service)

**Live Application:** [Open API](https://production-api-service-76wc.onrender.com/)

**Interactive API Documentation:** [Swagger UI](https://production-api-service-76wc.onrender.com/docs)
