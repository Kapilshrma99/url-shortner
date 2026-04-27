# Infrastructure

This project runs as a multi-container system through Docker Compose.

## Main Files

- `docker-compose.yml`
- `infra/nginx/nginx.conf`
- `infra/prometheus/prometheus.yml`
- `infra/postgres/init.sql`

## Services In Compose

### `postgres`

Primary relational database.

### `pgadmin`

Browser UI for inspecting PostgreSQL tables and data.

### `redis`

Cache and rate limiting store.

### `zookeeper` and `kafka`

Messaging backbone for analytics events.

### `url-service`

Management API.

### `redirect-service`

Low-latency redirect API.

### `analytics-service`

Consumer and analytics API.

### `gateway`

Nginx reverse proxy that exposes the backend on `localhost:8000`.

### `frontend`

React development server.

### `prometheus`

Metrics collection base.

### `grafana`

Dashboard visualization base.

### `migrate`

Runs Alembic migrations manually.

## Nginx Gateway Role

The gateway routes requests by path:

- `/api/v1/auth` -> `url-service`
- `/api/v1/urls` -> `url-service`
- `/api/v1/analytics/` -> `analytics-service`
- `/{short_code}` -> `redirect-service`

This gives the frontend one main API entrypoint.

## Local Ports

- `8000`: gateway
- `5173`: frontend
- `5432`: PostgreSQL
- `5050`: pgAdmin
- `6379`: Redis
- `9092`: Kafka
- `9090`: Prometheus
- `3000`: Grafana

## How To Think About Infra Here

This setup is for learning and local development, but it also mirrors real production concepts:

- reverse proxy
- service separation
- data stores
- async messaging
- observability

## Good Production Next Steps

- move to Kubernetes or ECS
- add managed Postgres and Redis
- add TLS termination
- add secrets manager
- add health checks and autoscaling
