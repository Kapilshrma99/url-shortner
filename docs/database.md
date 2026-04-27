# Database Guide

This document explains the PostgreSQL design and how to think about it at scale.

## Main Tables

### `users`

Stores application users.

Important fields:

- `email`: unique login identity
- `password_hash`: stored password hash
- `plan`: placeholder for product tiers
- `is_active`: soft account status

### `urls`

Stores short links.

Important fields:

- `short_code`: public short identifier
- `original_url`: destination URL
- `normalized_url`: normalized version for validation/consistency
- `custom_alias`: whether user chose the slug
- `redirect_type`: `301` or `302`
- `expires_at`: optional expiration
- `is_active`: enable/disable state
- `is_flagged`: abuse/security status
- `click_count`: denormalized total clicks

### `url_analytics_events`

Stores click-level analytics.

Important fields:

- `url_id`
- `short_code`
- `event_time`
- `country_code`
- `device_type`
- `referer`
- `browser_name`
- `bot_detected`

## Why PostgreSQL Works Well Here

PostgreSQL is a good fit because the system needs:

- unique constraints for aliases
- transactional writes
- relational links between users, URLs, and analytics
- strong query capabilities for dashboards

## Index Strategy

The main schema reference is [db_schema.sql](./db_schema.sql).

### URL Lookup Indexes

- `idx_urls_short_code`
- `idx_urls_lookup_covering`

These support the most important query in the system:

```sql
SELECT * FROM urls WHERE short_code = ?;
```

### User Dashboard Indexes

- `idx_urls_user_created`
- `idx_urls_user_active`

These help with user pages that list links by owner, status, and recency.

### Analytics Indexes

- `idx_analytics_url_id_event_time`
- `idx_analytics_short_code_event_time`
- `idx_analytics_country_event_time`
- `idx_analytics_device_event_time`

These support time-based rollups and breakdowns by link, country, or device.

## Scaling To 100M+ Analytics Rows

For very large analytics volume, the key idea is:

- keep `urls` relatively compact
- let `url_analytics_events` grow independently

Recommended next step:

- partition `url_analytics_events` by month on `event_time`

That keeps:

- index sizes smaller
- range queries faster
- retention cleanup easier

## Source Of Truth Vs Cache

- PostgreSQL is the source of truth
- Redis is a performance layer

If Redis loses data:

- redirect lookup still works through Postgres fallback
- analytics counters are still stored durably once consumed from Kafka

## Migrations

Alembic is used for schema management.

Main files:

- `alembic/env.py`
- `alembic/versions/20260425_0001_initial.py`

Apply migrations with:

```bash
docker compose run --rm migrate
```

## How To Explore Data

You can inspect PostgreSQL with pgAdmin.

Run the stack, then open:

`http://localhost:5050`

Connection details are documented in the project `README.md`.
