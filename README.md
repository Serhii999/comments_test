# Comments SPA

Django + Vue comments board. Local stack runs in Docker.

## Start

```bash
cp .env.example .env
docker compose up --build
```

- App: http://localhost
- API health: http://localhost/api/health/
- Django: http://localhost:8000/api/health/
- Vue: http://localhost:5173
- RabbitMQ UI: http://localhost:15672 (`comments` / `comments`)
- MinIO console: http://localhost:9001 (`minio` / `minio12345`)
- Elasticsearch: http://localhost:9200

## Database schema

`docs/schema.sql` describes the data model in MySQL syntax. Open it in MySQL Workbench via
**File → Import → Reverse Engineer MySQL Create Script**. The application itself uses PostgreSQL.

## API

- `GET /api/comments/?ordering=-created_at&page=1` — top-level comments with nested replies, 25 per page.
  `ordering`: `user_name`, `email`, `created_at`; prefix with `-` for descending.
- `POST /api/comments/` — create a comment (`user_name`, `email`, `home_page`, `text`, optional `parent`).
  With a JWT only `text` and optional `parent` are needed.
- `POST /api/auth/register/` — `user_name`, `email`, `password`, optional `home_page`.
- `POST /api/auth/login/` — `user_name`, `password`.
- `POST /api/auth/refresh/` — issues a new access token using the refresh cookie.
- `POST /api/auth/logout/` — revokes the refresh token and clears the cookie.
- `GET /api/auth/me/` — current user. Send the token as `Authorization: Bearer <access>`.

Auth requests accept JSON only. The access token (15 min) is returned in the response body and kept in memory.
The refresh token (7 days) is stored in an `HttpOnly`, `SameSite=Strict` cookie scoped to `/api/auth/`
and is rotated on every refresh. Set `JWT_REFRESH_COOKIE_SECURE=1` when serving over HTTPS
(default when `DJANGO_DEBUG=0`).

## Tests

```bash
docker compose exec backend python manage.py test
```

Run the stack in Docker. Django 5 needs Python 3.10 or newer if the backend is started outside containers.
