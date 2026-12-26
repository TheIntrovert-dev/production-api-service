# API Demonstration Screenshots

Screenshots are not fabricated or committed automatically. Capture real screenshots against a local server running with throwaway test credentials and save them in this directory.

## Recommended Screenshots

1. `01-swagger-docs.png` — Swagger UI at `http://127.0.0.1:8000/docs` showing Health, Authentication, Users, and Projects endpoints.
2. `02-register-201.png` — `POST /api/v1/auth/register` returning `201 Created` (verify `hashed_password` is absent).
3. `03-login-200.png` — `POST /api/v1/auth/login` returning `200 OK` (redact the `access_token` value before committing!).
4. `04-users-me-200.png` — Authenticated `GET /api/v1/users/me` returning `200 OK`.
5. `05-unauthorized-401.png` — Unauthenticated `GET /api/v1/projects` returning `401 Unauthorized`.
6. `06-forbidden-403.png` — Regular `user` calling `GET /api/v1/users` returning `403 Forbidden`.
7. `07-github-actions-pass.png` — Successful GitHub Actions CI run (`pip check`, `ruff check .`, `ruff format --check .`, `python -m pytest -v`).

## Capture Instructions

1. Start the API locally:
   ```bash
   uvicorn app.main:app --reload
   ```
2. Open `http://127.0.0.1:8000/docs`.
3. Use a disposable test account such as `demo@example.com` and a non-sensitive password.
4. Capture each response cleanly. Before saving or committing screenshots, redact any JWT bearer token, password, or personal information.
5. Push your commit to GitHub and capture the green CI workflow run under **Actions → CI**.
