# System Overview

This project is a production-style URL shortener platform similar to Bitly.

It is designed around a few focused services instead of one large backend:

- `url-service`: creates and manages short URLs
- `redirect-service`: serves redirect requests on the hot path
- `analytics-service`: consumes click events and stores analytics
- `frontend`: dashboard for users
- `gateway`: Nginx reverse proxy
- `postgres`: system of record
- `redis`: cache and rate limiting store
- `kafka`: analytics event queue
- `pgadmin`: database UI
- `prometheus` and `grafana`: observability foundations

## Why The System Is Split This Way

The redirect path has very different requirements from the management APIs.

- Redirects must be fast and simple
- URL creation can afford more validation and DB work
- Analytics should be asynchronous so user redirects are not slowed down

That is why the code separates:

- write-heavy management logic
- read-heavy redirect logic
- asynchronous analytics processing

## High-Level Diagram

```text
Browser
  |
  v
Nginx Gateway
  |---------------------> url-service -----------------> PostgreSQL
  |                         |
  |                         +--------------------------> Redis
  |
  |---------------------> redirect-service -----------> Redis
  |                         |                             |
  |                         +--------------------------> PostgreSQL
  |                         |
  |                         +--------------------------> Kafka
  |
  +---------------------> analytics-service ----------> PostgreSQL
```

## Main Responsibilities

### URL Service

- user registration and login
- JWT authentication
- create short links
- validate custom aliases
- enforce create rate limits
- list and update user-owned URLs

### Redirect Service

- resolve short code to target URL
- check cache first
- fall back to PostgreSQL if needed
- negative-cache missing codes
- return redirect immediately
- queue analytics in background

### Analytics Service

- consume click events from Kafka
- store analytics events
- increment click counts in PostgreSQL
- serve summary and per-link analytics

### Frontend

- authentication UI
- create and manage links
- view total analytics
- drill into per-link analytics

## Core Design Principles

### 1. Keep Redirects Fast

The redirect handler should do the minimum needed:

- resolve code
- validate active state
- return redirect

Any non-essential work is moved off the hot path.

### 2. Use PostgreSQL As Source Of Truth

PostgreSQL stores:

- users
- short URLs
- analytics events

Redis improves speed, but PostgreSQL remains authoritative.

### 3. Use Redis For Performance, Not Ownership

Redis is used for:

- URL lookup cache
- negative caching for misses
- rate limiting
- temporary click counters

If Redis is unavailable, the system still works with Postgres fallback.

### 4. Use Kafka For Event Decoupling

Redirect requests should not wait on analytics writes.

Kafka decouples:

- redirect request completion
- analytics persistence
- future enrichment pipelines

## How To Read The Codebase

Start from these files:

- `backend/url_service/app/main.py`
- `backend/redirect_service/app/main.py`
- `backend/analytics_service/app/main.py`
- `frontend/src/pages/App.jsx`
- `docker-compose.yml`

Then move into:

- routers
- services
- shared modules

## Current Scope

This codebase is a strong learning and starter platform. It already includes:

- JWT auth
- Redis caching
- Kafka analytics
- Alembic migrations
- pgAdmin support

It does not yet include every enterprise feature such as:

- refresh tokens
- email verification
- distributed tracing
- multi-region failover
- partitioned analytics tables in live migrations
