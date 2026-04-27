FROM python:3.12-slim

WORKDIR /app

COPY backend /app/backend

RUN pip install --no-cache-dir fastapi uvicorn[standard] sqlalchemy asyncpg redis aiokafka pydantic-settings ua-parser user-agents pyjwt

CMD ["uvicorn", "backend.redirect_service.app.main:app", "--host", "0.0.0.0", "--port", "8002"]
