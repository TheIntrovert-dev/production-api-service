# Engineering Audit — Production API Service

Repository: https://github.com/TheIntrovert-dev/production-api-service

Audit Scope: Full codebase inspection covering FastAPI entry point, configuration, security, authentication, authorization, SQLAlchemy models, Alembic migrations, API routes, schemas, dependency injection, tests, dependencies, GitHub Actions CI, and documentation.

---

## Summary of Findings

| ID | File / Location | Severity | Status |
| --- | --- | --- | --- |
| SEC-001 | `app/core/config.py` | Critical | Fixed |
| SEC-002 | `app/main.py` | High | Fixed |
| SEC-003 | `app/core/security.py`, `app/api/deps.py` | High | Fixed |
| DB-001 | `migrations/versions/` | High | Fixed |
| SEC-004 | `app/api/v1/endpoints/auth.py` | Medium | Fixed |
| SEC-005 | `app/api/v1/endpoints/users.py` | Medium | Documented (behaviour trade-off) |
| SEC-006 | `app/main.py` | Medium | Documented (deployment-dependent) |
| DB-002 | `app/database/session.py` | Medium | Fixed |
| QA-001 | `tests/` | Medium | Fixed |
| CI-001 | `.github/workflows/ci.yml` | Medium | Fixed |
| DOC-001 | `README.md`, `docs/` | Medium | Fixed |
| SEC-007 | `app/api/v1/endpoints/users.py`, `app/schemas/user.py` | Low | Fixed |
| DB-003 | `app/database/session.py` | Low | Fixed |
| FMT-001 | `app/core/security.py`, `app/main.py`, `tests/test_auth.py`, `tests/test_projects.py` | Low | Fixed |
| ENV-001 | `.gitignore` | Low | Fixed |

---

## Detailed Findings

### SEC-001 — Insecure default JWT secret and missing production startup validation
- **File / Location**: `app/core/config.py` (`Settings.secret_key`)
- **Severity**: Critical
- **Description**: `Settings.secret_key` defaults to `"development-only-change-this-secret"` and performs no validation when `ENVIRONMENT=production`. A misconfigured production deployment would silently sign JWTs with a publicly known key.
- **Why it matters**: Anyone who knows the repository's default secret can forge valid JWTs for any user, including administrators.
- **Recommended correction**: Add a `@model_validator(mode="after")` on `Settings` that refuses to start in `production` (case-insensitive) if `secret_key` is a known placeholder, shorter than 32 characters, or if `debug` is enabled, or if `cors_origins` contains `"*"`.
- **Fixed**: Yes
- **Verification**: Unit tests asserting `Settings` raises `ValueError` for insecure production configs and succeeds for valid production and isolated test configs.

### SEC-002 — Missing security response headers
- **File / Location**: `app/main.py`
- **Severity**: High
- **Description**: API responses do not set standard hardening headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Cache-Control` for API responses).
- **Why it matters**: Hardening headers mitigate MIME-sniffing, clickjacking, referrer leakage, and accidental caching of authenticated responses by shared proxies.
- **Recommended correction**: Add a lightweight HTTP middleware in `app/main.py` setting `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Cache-Control: no-store` on `/api/` responses.
- **Fixed**: Yes
- **Verification**: Automated test asserting security headers are present on `/health` and `/api/v1/...` responses.

### SEC-003 — JWT decoding does not require `exp` and `sub` claims
- **File / Location**: `app/core/security.py`, `app/api/deps.py`
- **Severity**: High
- **Description**: `decode_access_token` calls `jwt.decode` without `options={"require": ["exp", "sub"]}`. Also `create_access_token` invokes `datetime.now(UTC)` twice, creating slight `iat`/`exp` drift.
- **Why it matters**: Tokens missing an `exp` claim could be accepted indefinitely if signed with the same key.
- **Recommended correction**: Capture `now = datetime.now(UTC)` once in `create_access_token`, enforce `options={"require": ["exp", "sub"]}` in `decode_access_token`, and keep rejecting invalid/non-integer/inactive user subjects with `401`.
- **Fixed**: Yes
- **Verification**: Unit/API tests covering expired tokens, tokens missing `exp`, malformed tokens, and valid tokens.

### DB-001 — No initial Alembic migration exists
- **File / Location**: `migrations/versions/`
- **Severity**: High
- **Description**: `migrations/versions/` contains only `.gitkeep`. Running `alembic upgrade head` against a fresh database creates zero tables.
- **Why it matters**: Controlled deployments and CI cannot rely on migrations until at least an initial revision exists.
- **Recommended correction**: Add a reviewed initial Alembic migration creating `users` and `projects` tables with their constraints and indexes, matching SQLAlchemy models for both SQLite and PostgreSQL.
- **Fixed**: Yes
- **Verification**: Automated test running `alembic upgrade head` and `alembic downgrade base` against an isolated temporary SQLite database.

### SEC-004 — Registration TOCTOU race condition on duplicate email
- **File / Location**: `app/api/v1/endpoints/auth.py` (`register`)
- **Severity**: Medium
- **Description**: Checking `select(User)` before `db.commit()` without catching `IntegrityError` means two concurrent registrations with the same email can result in an unhandled `500` instead of `409 Conflict`.
- **Why it matters**: Database uniqueness constraints should always be backed by graceful rollback and conflict handling.
- **Recommended correction**: Wrap `db.commit()` in `try`/`except IntegrityError`, call `db.rollback()`, and return `409 Conflict`.
- **Fixed**: Yes
- **Verification**: Automated test simulating duplicate registration and `IntegrityError` rollback.

### SEC-005 — Admin self-deactivation is not blocked
- **File / Location**: `app/api/v1/endpoints/users.py` (`deactivate_user`)
- **Severity**: Medium
- **Description**: An administrator can call `PATCH /api/v1/users/{user_id}/deactivate` on their own ID, potentially leaving no active administrators.
- **Why it matters**: Self-lockout can require manual database intervention in production.
- **Recommended correction**: Consider disallowing self-deactivation with `400 Bad Request` or requiring an out-of-band admin recovery procedure.
- **Fixed**: No (documented as a deliberate behaviour trade-off pending product decision).
- **Verification**: N/A — documented in `docs/SECURITY.md` and `docs/REHABILITATION_REPORT.md`.

### SEC-006 — Deployment-level controls (HTTPS, TrustedHost, rate limiting)
- **File / Location**: `app/main.py`
- **Severity**: Medium
- **Description**: Rate limiting on `/api/v1/auth/login` and `/api/v1/auth/register`, `TrustedHostMiddleware`, and TLS termination are not implemented in application code.
- **Why it matters**: Without rate limiting, authentication endpoints are vulnerable to brute-force attacks. `TrustedHostMiddleware` and TLS depend on the deployment reverse proxy/load balancer.
- **Recommended correction**: Enforce rate limiting, TLS, and host filtering at the API gateway / reverse proxy (e.g., nginx, Caddy, Cloudflare) or add a dedicated rate-limiter dependency when deploying to production.
- **Fixed**: No (avoiding blind middleware/extra dependencies without a concrete deployment target).
- **Verification**: Documented in `docs/SECURITY.md` and `README.md`.

### DB-002 — SQLite foreign keys not enabled per connection
- **File / Location**: `app/database/session.py`
- **Severity**: Medium
- **Description**: SQLite disables foreign key enforcement by default, so `ondelete="CASCADE"` and FK constraints are ignored during local SQLite runs.
- **Why it matters**: Local behavior diverges from PostgreSQL, hiding invalid foreign key references or orphan rows.
- **Recommended correction**: Attach a SQLAlchemy `connect` event listener on SQLite engines to execute `PRAGMA foreign_keys=ON`.
- **Fixed**: Yes
- **Verification**: Test verifying `IntegrityError` on invalid `owner_id` and cascade deletion of projects when a user is deleted.

### QA-001 — Missing test coverage across auth, validation, DB, and headers
- **File / Location**: `tests/`
- **Severity**: Medium
- **Description**: Tests do not yet cover expired/malformed tokens, invalid payloads, pagination bounds, security headers, production config validation, FK/cascade constraints, transaction rollback, or Alembic migrations.
- **Why it matters**: Critical failure paths and security guarantees should be verified automatically.
- **Recommended correction**: Expand `tests/` with focused, isolated tests covering all categories.
- **Fixed**: Yes
- **Verification**: `python -m pytest -v`.

### CI-001 — GitHub Actions CI missing format check and full lint scope
- **File / Location**: `.github/workflows/ci.yml`
- **Severity**: Medium
- **Description**: CI runs `ruff check app tests migrations` but does not run `ruff check .` or `ruff format --check .`.
- **Why it matters**: Formatting drift and issues in top-level Python files can slip into `main`.
- **Recommended correction**: Update CI to run `pip check`, `ruff check .`, `ruff format --check .`, and `python -m pytest -v` with explicit non-secret test environment variables.
- **Fixed**: Yes
- **Verification**: YAML validation and local execution of the exact CI commands.

### DOC-001 — Documentation gaps
- **File / Location**: `README.md`, `docs/`
- **Severity**: Medium
- **Description**: `README.md` lacks a Mermaid architecture diagram, Linux setup steps, CI status badge, curl examples, license/roadmap sections, and links to canonical documentation files (`docs/ARCHITECTURE.md`, `docs/API_REFERENCE.md`, `docs/SECURITY.md`, `docs/screenshots/`).
- **Why it matters**: Clear, accurate documentation is essential for recruiter and engineering review.
- **Recommended correction**: Rewrite `README.md` using the real repo URL, add canonical docs matching the exact implementation, and add `docs/screenshots/README.md` with manual capture instructions.
- **Fixed**: Yes
- **Verification**: Manual cross-check against routes, schemas, and config.

### SEC-007 — `PATCH /api/v1/users/me` accepts explicit `full_name: null`
- **File / Location**: `app/api/v1/endpoints/users.py` (`update_current_user`)
- **Severity**: Low
- **Description**: Sending `{"full_name": null}` passes Pydantic validation (`full_name: str | None`) and assigns `None` to the non-nullable `User.full_name` column, causing a `500 IntegrityError`.
- **Why it matters**: Clients sending `null` should receive a `422` validation error, not a server crash.
- **Recommended correction**: Make `UserUpdate.full_name` non-nullable (`str = Field(min_length=2, max_length=120)`) or reject `None` via a field validator / check.
- **Fixed**: Yes
- **Verification**: Test asserting `PATCH /api/v1/users/me` with `{"full_name": null}` returns `422`.

### DB-003 — `get_db` does not explicitly roll back on unhandled exception
- **File / Location**: `app/database/session.py`
- **Severity**: Low
- **Description**: `get_db` closes the session in `finally` without an explicit `except: db.rollback(); raise`.
- **Why it matters**: Explicit rollback guarantees clean transaction hygiene if an error occurs mid-request.
- **Recommended correction**: Add `except Exception: db.rollback(); raise` in `get_db`.
- **Fixed**: Yes
- **Verification**: Code review and transaction rollback test.

### FMT-001 — Ruff formatting drift
- **File / Location**: `app/core/security.py`, `app/main.py`, `tests/test_auth.py`, `tests/test_projects.py`
- **Severity**: Low
- **Description**: 4 files fail `python -m ruff format --check .`.
- **Why it matters**: Consistent formatting reduces noisy diffs.
- **Recommended correction**: Run `python -m ruff format .` and verify the diff.
- **Fixed**: Yes
- **Verification**: `python -m ruff format --check .`.

### ENV-001 — Extra local directories not ignored in `.gitignore`
- **File / Location**: `.gitignore`
- **Severity**: Low
- **Description**: `.venv-1/` is present locally and not covered by `.gitignore` (only `.venv/` is).
- **Why it matters**: Prevents accidental commits of extra virtualenvs.
- **Recommended correction**: Add `.venv-*/` pattern? Actually, keep `.gitignore` minimal and clean — add `venv/` and `.venv-*/`.
- **Fixed**: Yes
- **Verification**: `git status`.
