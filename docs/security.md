# Security model and remaining work

Implemented:
- Passwords hashed with Argon2 through pwdlib.
- Password hashes excluded from API response schemas.
- JWT signature and expiration validation.
- Inactive accounts cannot authenticate.
- Public registration always creates a normal user.
- Role checks on user listing and deactivation.
- Project ownership checks; unauthorized project reads return 404 to reduce resource enumeration.

Not yet implemented:
- Refresh tokens and revocation.
- Rate limiting and brute-force protection.
- Email verification and password reset.
- Admin bootstrap/invitation workflow.
- Comprehensive audit logging.
- CSRF protection for cookie-based auth (the current API uses bearer tokens).
- Production secret management, TLS and security review.

Do not deploy this scaffold with the development secret or without completing the remaining controls.
