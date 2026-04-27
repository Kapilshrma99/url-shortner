FROM python:3.12-slim

WORKDIR /app

COPY alembic.ini /app/alembic.ini
COPY alembic /app/alembic
COPY backend /app/backend

RUN pip install --no-cache-dir fastapi uvicorn[standard] sqlalchemy asyncpg psycopg2-binary redis aiokafka pydantic-settings python-multipart pyjwt email-validator alembic

CMD ["uvicorn", "backend.url_service.app.main:app", "--host", "0.0.0.0", "--port", "8001"]
