# URL Shortener Platform

Production-style starter for a Bitly-like URL shortener built with:

- FastAPI microservices
- PostgreSQL
- Redis
- Kafka
- React + Vite
- Docker Compose

## Documentation

Start with:

- `docs/README.md`
- `docs/architecture.md`
- `docs/database.md`

## Services

- `gateway`: Nginx entrypoint
- `url-service`: create/manage links
- `redirect-service`: low-latency redirect lookups
- `analytics-service`: Kafka consumer for click events
- `frontend`: dashboard UI

## Run

1. Copy `.env.example` to `.env`
2. Start everything:

```bash
docker compose up --build
```

3. Apply migrations if you want schema managed explicitly:

```bash
docker compose run --rm migrate
```

3. Open:

- API gateway: `http://localhost:8000`
- Frontend: `http://localhost:5173`
- pgAdmin: `http://localhost:5050`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000`

## Default flow

- Create a short URL from the dashboard
- Redirect with `http://localhost:8000/{short_code}`
- View analytics in the dashboard

## Notes

- Geo lookup is stubbed with a simple header/IP parser and can be replaced with MaxMind.
- Malware filtering uses a local denylist pattern check and is ready for external threat feeds.
- Rate limiting is Redis-backed.
- JWT auth, user-scoped URLs, and per-link analytics are included in this pass.
- pgAdmin is included for direct Postgres inspection.

## pgAdmin

Login:

- Email: value of `PGADMIN_DEFAULT_EMAIL`
- Password: value of `PGADMIN_DEFAULT_PASSWORD`

Server connection inside pgAdmin:

- Host: `postgres`
- Port: `5432`
- Database: `url_shortener`
- Username: `url_user`
- Password: `url_pass`

## Scale Notes

- Redirect path is Redis-first, with negative-cache protection for misses and Postgres fallback if Redis is unavailable.
- Redirect events are published asynchronously so the hot path is not blocked on Kafka or database writes.
- `urls.short_code` is indexed for primary lookup, with additional multi-column indexes for large user-owned datasets.
- `url_analytics_events` is indexed for per-link and time-based reporting; at 100M+ rows, move this table to monthly partitions.
