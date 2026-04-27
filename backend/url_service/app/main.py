from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.shared.config import settings
from backend.shared.database import AsyncSessionLocal
from backend.url_service.app.routers.auth import router as auth_router
from backend.url_service.app.routers.urls import router as urls_router
from backend.url_service.app.services.url_service import URLService


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with AsyncSessionLocal() as session:
        await URLService.bootstrap(session)
    yield


app = FastAPI(title="url-service", lifespan=lifespan)
allowed_origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)
app.include_router(urls_router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
