# API Reference

Base URL (local development): `http://127.0.0.1:8000`

Interactive documentation generated from the OpenAPI schema:
- Swagger UI: `/docs`
- ReDoc: `/redoc`
- OpenAPI JSON: `/openapi.json`

## Authentication

Protected endpoints require a JWT bearer token in the `Authorization` header:

```http
Authorization: Bearer <REDACTED_JWT_TOKEN>
```

Tokens are signed with `HS256` and require both `exp` and `sub` claims. Default lifetime is `ACCESS_TOKEN_EXPIRE_MINUTES=30`.

Roles: `user` (default for public registration), `manager`, `admin`.

## Security Headers

All responses include:
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: strict-origin-when-cross-origin`

All `/api/` responses additionally include:
- `Cache-Control: no-store`

## Endpoints

### Health

#### `GET /health`
Returns service health status. Authentication: none.

Response `200 OK`:
```json
{
  "status": "ok",
  "service": "Production API Service"
}
```

### Authentication (`/api/v1/auth`)

#### `POST /api/v1/auth/register`
Creates a new account with the `user` role. Email is normalized to lowercase. Extra fields such as `"role": "admin"` are ignored.

Request body:
```json
{
  "email": "developer@example.com",
  "full_name": "Example Developer",
  "password": "A-Strong-Password-123"
}
```
Validation: `email` (valid email), `full_name` (2–120 chars), `password` (10–128 chars).

Responses:
- `201 Created`: `UserRead`
- `409 Conflict`: Email already registered
- `422 Unprocessable Entity`: Validation error

#### `POST /api/v1/auth/login`
Authenticates a user and returns a bearer access token.

Request body:
```json
{
  "email": "developer@example.com",
  "password": "A-Strong-Password-123"
}
```

Responses:
- `200 OK`: `{"access_token": "<REDACTED_JWT_TOKEN>", "token_type": "bearer"}`
- `401 Unauthorized`: Invalid email or password
- `403 Forbidden`: Account is inactive

### Users (`/api/v1/users`)

#### `GET /api/v1/users/me`
Returns the authenticated user's profile. Auth: bearer token.
- `200 OK`: `UserRead`
- `401 Unauthorized`: Missing, invalid, expired, or deactivated user token

#### `PATCH /api/v1/users/me`
Updates `full_name` on the authenticated user's profile. Explicit `null` is rejected with `422`. Auth: bearer token.

Request body:
```json
{
  "full_name": "Updated Name"
}
```
- `200 OK`: Updated `UserRead`
- `401 Unauthorized`
- `422 Unprocessable Entity`: Invalid or `null` `full_name`

#### `GET /api/v1/users`
Lists users with pagination. Auth: `admin` or `manager`.

Query params: `skip` (`>= 0`, default `0`), `limit` (`1–100`, default `20`).
- `200 OK`: `list[UserRead]`
- `401 Unauthorized`
- `403 Forbidden`
- `422 Unprocessable Entity`: Invalid pagination bounds

#### `PATCH /api/v1/users/{user_id}/deactivate`
Sets `is_active = false` on a user account. Auth: `admin`.
- `200 OK`: Updated `UserRead`
- `401 Unauthorized`
- `403 Forbidden`
- `404 Not Found`

### Projects (`/api/v1/projects`)

#### `POST /api/v1/projects`
Creates a project owned by the authenticated user. Auth: bearer token.

Request body:
```json
{
  "name": "Portfolio API",
  "description": "A backend engineering project"
}
```
Validation: `name` (2–160 chars), `description` (optional, max 5000 chars).
- `201 Created`: `ProjectRead`
- `401 Unauthorized`
- `422 Unprocessable Entity`

#### `GET /api/v1/projects`
Lists projects with pagination. Regular users see only their own; `manager` and `admin` see all. Auth: bearer token.

Query params: `skip` (`>= 0`, default `0`), `limit` (`1–100`, default `20`).
- `200 OK`: `list[ProjectRead]`
- `401 Unauthorized`
- `422 Unprocessable Entity`: Invalid pagination bounds

#### `GET /api/v1/projects/{project_id}`
Retrieves a single project by ID. Regular users can only read their own; unauthorized reads return `404`. Auth: bearer token.
- `200 OK`: `ProjectRead`
- `401 Unauthorized`
- `404 Not Found`

#### `DELETE /api/v1/projects/{project_id}`
Deletes a project. Allowed only for the project owner or an `admin` (managers cannot delete others' projects). Auth: bearer token.
- `204 No Content`
- `401 Unauthorized`
- `404 Not Found`

## Schemas

### `UserRead`
| Field | Type | Notes |
| --- | --- | --- |
| `id` | `int` | Primary key |
| `email` | `str` | Normalized lowercase email |
| `full_name` | `str` | 2–120 chars |
| `role` | `"admin" \| "manager" \| "user"` | Account role |
| `is_active` | `bool` | Active flag |
| `created_at` | `datetime` | UTC ISO-8601 timestamp |

### `ProjectRead`
| Field | Type | Notes |
| --- | --- | --- |
| `id` | `int` | Primary key |
| `name` | `str` | 2–160 chars |
| `description` | `str \| null` | Optional description |
| `owner_id` | `int` | Owning user's ID |
| `created_at` | `datetime` | UTC ISO-8601 timestamp |
