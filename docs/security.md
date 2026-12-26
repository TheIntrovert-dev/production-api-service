# Security Model and Remaining Work

## Implemented Controls

- **Password hashing**: Argon2 via `pwdlib[argon2]`; password hashes are never included in API response schemas.
- **Secret validation**: When `ENVIRONMENT=production`, startup fails if `SECRET_KEY` is shorter than 32 characters or matches known development placeholders, if `DEBUG=true`, or if `CORS_ORIGINS` contains `"*"`.
- **JWT validation**: `HS256` tokens require both `exp` and `sub` claims; single UTC timestamp for `iat`/`exp`.
- **Inactive account blocking**: Deactivated users cannot log in (`403`) and existing tokens are rejected (`401`).
- **Role safety**: Public registration ignores extra fields and always creates `user`.
- **Authorization & ownership**: Role checks guard `GET /users` (`admin`/`manager`) and `PATCH /users/{id}/deactivate` (`admin`). Project deletion is restricted to owner or `admin`. Unauthorized project reads/deletes return `404` to reduce resource enumeration.
- **Database safety**: Parameterized SQLAlchemy ORM queries; `IntegrityError` handling with rollback on duplicate registration; SQLite `PRAGMA foreign_keys=ON` enabled per connection; explicit rollback on unhandled exceptions in `get_db`.
- **Input validation**: Pydantic validation rejects malformed emails, short passwords, invalid pagination bounds, and explicit `null` for `UserUpdate.full_name`.
- **Security headers**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Cache-Control: no-store` on `/api/` responses.
- **Git hygiene**: `.env`, `*.db`, and virtualenv folders are ignored in `.gitignore`.

## Not Yet Implemented (Required Before Production Use)

- Refresh tokens and token revocation list.
- Rate limiting and brute-force protection on authentication endpoints.
- Email verification and password reset flows.
- Admin provisioning/invitation workflow (do not expose public admin registration).
- Guard preventing an admin from deactivating their own account.
- Comprehensive audit logging for privileged actions.
- Production secret management, key rotation, TLS termination, and `TrustedHostMiddleware` (configure to match the target deployment proxy/domain).
- Security review and dependency vulnerability scanning.

Do not deploy this service with development secrets or without completing the remaining controls above.
