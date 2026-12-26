# API Reference

Base URL (local development): `http://127.0.0.1:8000`

Interactive documentation generated from the OpenAPI schema is available at:
- Swagger UI: `/docs`
- ReDoc: `/redoc`
- OpenAPI JSON: `/openapi.json`

## Authentication

Protected endpoints require a JWT bearer token in the `Authorization` header:

```http
Authorization: Bearer <access_token>
```

Tokens are issued by `POST /api/v1/auth/login` using `HS256` and expire after `ACCESS_TOKEN_EXPIRE_MINUTES` (default: `30`).

Roles:
- `user` (default for public registration)
- `manager`
- `admin`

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

---

### Authentication (`/api/v1/auth`)

#### `POST /api/v1/auth/register`
Creates a new account with the `user` role. Email addresses are normalized to lowercase.

Request body:
```json
{
  "email": "developer@example.com",
  "full_name": "Example Developer",
  "password": "A-Strong-Password-123"
}
```
Validation: `full_name` (2-120 chars), `password` (10-128 chars).

Responses:
- `201 Created`: `UserRead` object (never includes `hashed_password`).
- `409 Conflict`: Email is already registered.
- `422 Unprocessable Entity`: Validation error.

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
- `200 OK`:
```json
{
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```
- `401 Unauthorized`: Invalid email or password.
- `403 Forbidden`: Account is inactive.

---

### Users (`/api/v1/users`)

#### `GET /api/v1/users/me`
Returns the currently authenticated user's profile. Authentication: bearer token.

Responses:
- `200 OK`: `UserRead`
- `401 Unauthorized`: Missing, invalid, expired, or deactivated user token.

#### `PATCH /api/v1/users/me`
Updates mutable fields on the authenticated user's profile. Authentication: bearer token.

Request body:
```json
{
  "full_name": "Updated Name"
}
```

Responses:
- `200 OK`: Updated `UserRead`
- `401 Unauthorized`

#### `GET /api/v1/users`
Lists users with pagination. Authentication: `admin` or `manager` role.

Query parameters:
- `skip` (int, default `0`, min `0`)
- `limit` (int, default `20`, range `1`-`100`)

Responses:
- `200 OK`: `list[UserRead]`
- `401 Unauthorized`
- `403 Forbidden`: Insufficient permissions.

#### `PATCH /api/v1/users/{user_id}/deactivate`
Deactivates a user account (`is_active = false`). Authentication: `admin` role.

Responses:
- `200 OK`: Updated `UserRead`
- `401 Unauthorized`
- `403 Forbidden`: Insufficient permissions.
- `404 Not Found`: User does not exist.

---

### Projects (`/api/v1/projects`)

#### `POST /api/v1/projects`
Creates a project owned by the authenticated user. Authentication: bearer token.

Request body:
```json
{
  "name": "Portfolio API",
  "description": "A backend engineering project"
}
```
Validation: `name` (2-160 chars), `description` (optional, max 5000 chars).

Responses:
- `201 Created`: `ProjectRead`
- `401 Unauthorized`

#### `GET /api/v1/projects`
Lists projects with pagination. Regular users see only their own projects; `manager` and `admin` users see all projects. Authentication: bearer token.

Query parameters:
- `skip` (int, default `0`, min `0`)
- `limit` (int, default `20`, range `1`-`100`)

Responses:
- `200 OK`: `list[ProjectRead]`
- `401 Unauthorized`

#### `GET /api/v1/projects/{project_id}`
Retrieves a single project by ID. Regular users can only read their own projects; unauthorized reads return `404` to avoid resource enumeration. Authentication: bearer token.

Responses:
- `200 OK`: `ProjectRead`
- `401 Unauthorized`
- `404 Not Found`: Project does not exist or belongs to another user.

#### `DELETE /api/v1/projects/{project_id}`
Deletes a project. Restricted to the project owner or an `admin` (managers cannot delete other users' projects). Authentication: bearer token.

Responses:
- `204 No Content`
- `401 Unauthorized`
- `404 Not Found`: Project does not exist or caller is not authorized to delete it.

## Schemas

### `UserRead`
| Field | Type | Notes |
| --- | --- | --- |
| `id` | `int` | Primary key |
| `email` | `str` | Lowercase email |
| `full_name` | `str` | 2-120 chars |
| `role` | `"admin" \| "manager" \| "user"` | Account role |
| `is_active` | `bool` | Account active flag |
| `created_at` | `datetime` | UTC ISO-8601 timestamp |

### `ProjectRead`
| Field | Type | Notes |
| --- | --- | --- |
| `id` | `int` | Primary key |
| `name` | `str` | 2-160 chars |
| `description` | `str \| null` | Optional description |
| `owner_id` | `int` | Owning user's ID |
| `created_at` | `datetime` | UTC ISO-8601 timestamp |
