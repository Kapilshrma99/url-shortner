# Local Development And Operations

This document explains how to run and inspect the system locally.

## Prerequisites

- Docker Desktop
- Docker Compose

## First Run

1. Copy `.env.example` to `.env`
2. Start the stack:

```bash
docker compose up --build
```

3. Apply migrations if needed:

```bash
docker compose run --rm migrate
```

## Useful URLs

- Gateway: `http://localhost:8000`
- Frontend: `http://localhost:5173`
- pgAdmin: `http://localhost:5050`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000`

## pgAdmin Setup

Login using:

- Email: `PGADMIN_DEFAULT_EMAIL`
- Password: `PGADMIN_DEFAULT_PASSWORD`

Then add a server with:

- Host: `postgres`
- Port: `5432`
- Database: `url_shortener`
- Username: `url_user`
- Password: `url_pass`

## Common Local Tasks

### Rebuild Containers

```bash
docker compose up --build
```

### Stop Everything

```bash
docker compose down
```

### Remove Volumes Too

```bash
docker compose down -v
```

### Re-run Migrations

```bash
docker compose run --rm migrate
```

## Good Files To Inspect While Learning

- `docker-compose.yml`
- `infra/nginx/nginx.conf`
- `backend/shared/models.py`
- `backend/url_service/app/services/url_service.py`
- `backend/redirect_service/app/services/redirect_service.py`
- `backend/analytics_service/app/services/consumer.py`
