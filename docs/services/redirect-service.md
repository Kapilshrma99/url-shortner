# Redirect Service

The redirect service handles the most latency-sensitive part of the platform:

- turning a short code into a real destination URL

## Main Files

- `backend/redirect_service/app/main.py`
- `backend/redirect_service/app/routers/redirect.py`
- `backend/redirect_service/app/services/redirect_service.py`

## Main Endpoint

- `GET /{short_code}`

## Redirect Flow

1. Receive the short code
2. Check Redis for cached URL metadata
3. If not found, check whether the code was recently negative-cached
4. If still not found, query PostgreSQL
5. Cache the result if found
6. Validate active state and expiration
7. Return redirect response
8. Queue click analytics asynchronously

## Why This Service Exists Separately

Redirect traffic is different from management traffic.

It needs:

- fewer dependencies in the hot path
- lower latency
- simpler logic
- easier horizontal scaling

## Redis Caching Strategy

The cache stores a small URL payload:

- target URL
- active state
- expiration
- redirect type
- flagged state
- URL ID

Two cache patterns are used:

### Positive Cache

Caches working short codes for fast future resolution.

### Negative Cache

Caches missing short codes briefly so repeated misses do not hammer Postgres.

## Fallback Logic

If Redis fails:

- the service still queries Postgres
- redirects continue working

This is important because cache should improve performance, not become a single point of failure.

## How Click Tracking Works

The redirect response is not blocked on analytics persistence.

Instead:

1. service creates a background task
2. task publishes click event to Kafka
3. analytics-service persists the event later

This is one of the most important design choices in the system.

## 1k RPS Considerations

This codebase is a starter, but the redirect path already follows the right shape for higher throughput:

- stateless service
- Redis-first reads
- no synchronous analytics DB write in request path
- multi-worker Uvicorn config in Compose

To push further in production, add:

- more replicas behind gateway
- dedicated read replica for fallback reads
- metrics for cache hit ratio and p95/p99 latency
- Nginx upstream health checks and rate limits

## Safe Change Areas

- change cache TTL behavior in `backend/shared/config.py`
- change resolution logic in `redirect_service.py`
- change redirect HTTP behavior in `routers/redirect.py`
