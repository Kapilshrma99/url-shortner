# Shared Backend Modules

The `backend/shared` package contains code used by multiple services.

## Main Files

- `backend/shared/config.py`
- `backend/shared/database.py`
- `backend/shared/redis_client.py`
- `backend/shared/kafka.py`
- `backend/shared/models.py`
- `backend/shared/security.py`
- `backend/shared/utils/base62.py`

## What Each Module Does

### `config.py`

Loads environment variables into a typed settings object.

This is where service-wide defaults live, such as:

- database URLs
- Redis URL
- Kafka topic
- JWT settings
- cache TTLs

### `database.py`

Creates the async SQLAlchemy engine and session factory.

All services use this to talk to PostgreSQL.

### `redis_client.py`

Creates the shared Redis client.

Used for:

- URL cache
- negative cache
- rate limiting
- temporary counters

### `kafka.py`

Wraps Kafka publishing logic.

Right now it is primarily used by redirect-service to emit click events.

### `models.py`

Defines SQLAlchemy models for:

- users
- URLs
- analytics events

It also contains the core indexes that reflect the database design.

### `security.py`

Contains:

- URL normalization
- malicious URL detection
- alias validation
- password hashing and verification
- JWT encode/decode helpers
- IP hashing

### `utils/base62.py`

Converts numeric IDs into Base62 short codes.

## Why Shared Modules Matter

Without a shared package, each service would repeat:

- DB setup
- auth helpers
- model definitions
- caching clients

This keeps the code more consistent and easier to maintain.
