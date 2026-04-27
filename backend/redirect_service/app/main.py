from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.shared.kafka import kafka_publisher
from backend.redirect_service.app.routers.redirect import router as redirect_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await kafka_publisher.start()
    yield
    await kafka_publisher.stop()


app = FastAPI(title="redirect-service", lifespan=lifespan)
app.include_router(redirect_router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
