# URL Service

The URL service is the management API of the system.

It handles:

- user registration
- user login
- current user lookup
- create short URLs
- list user-owned URLs
- update user-owned URLs

## Main Files

- `backend/url_service/app/main.py`
- `backend/url_service/app/routers/auth.py`
- `backend/url_service/app/routers/urls.py`
- `backend/url_service/app/services/auth_service.py`
- `backend/url_service/app/services/url_service.py`
- `backend/url_service/app/dependencies/auth.py`

## API Endpoints

### Auth

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

### URL Management

- `POST /api/v1/urls`
- `GET /api/v1/urls`
- `PATCH /api/v1/urls/{url_id}`

## How Authentication Works

1. User registers or logs in
2. Service creates a JWT
3. Frontend stores the token
4. Future requests send `Authorization: Bearer <token>`
5. `get_current_user` validates token and loads the user from PostgreSQL

## How URL Creation Works

The main logic is in `url_service.py`.

Steps:

1. Validate and normalize the original URL
2. Check whether the URL looks malicious
3. Validate the custom alias if one is provided
4. Insert the URL row
5. Generate Base62 short code if custom alias was not supplied
6. Commit to Postgres
7. Cache the URL mapping in Redis

## Base62 Encoding

For generated short codes, the service uses a Base62 conversion of the row ID.

Why this is useful:

- simple and deterministic
- compact URLs
- no collision handling for generated IDs

Implementation lives in:

- `backend/shared/utils/base62.py`

## Rate Limiting

Create operations are rate-limited using Redis.

Current behavior:

- rate limit key is based on client IP
- a request counter is stored with 60 second expiry
- if the threshold is exceeded, the service returns `429`

This is intentionally simple and can later be expanded to:

- per-user limits
- different paid-plan quotas
- burst and sustained windows

## Safe Change Areas

If you want to modify behavior:

- change auth logic in `auth_service.py`
- change validation rules in `url_service.py`
- change API contracts in `schemas/`
- change rate limiting in `routers/urls.py`

## Important Teaching Point

This service owns business rules.

That means:

- redirect-service should not create links
- analytics-service should not validate aliases

Keeping those boundaries clear makes the system easier to scale and reason about.
