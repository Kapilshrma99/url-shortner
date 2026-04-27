import asyncio
from contextlib import asynccontextmanager, suppress

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.analytics_service.app.dependencies.auth import get_current_user_id
from backend.shared.config import settings
from backend.analytics_service.app.services.consumer import analytics_consumer
from backend.shared.database import get_db
from backend.shared.models import AnalyticsEvent, ShortURL


consumer_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global consumer_task
    await analytics_consumer.start()
    consumer_task = asyncio.create_task(analytics_consumer.run())
    yield
    if consumer_task:
        consumer_task.cancel()
        with suppress(asyncio.CancelledError):
            await consumer_task
    await analytics_consumer.stop()


app = FastAPI(title="analytics-service", lifespan=lifespan)
allowed_origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.get("/api/v1/analytics/summary")
async def analytics_summary(
    db: AsyncSession = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id),
) -> dict:
    total_clicks = await db.scalar(
        select(func.count())
        .select_from(AnalyticsEvent)
        .join(ShortURL, ShortURL.id == AnalyticsEvent.url_id)
        .where(ShortURL.user_id == current_user_id)
    )
    top_links = await db.execute(
        select(
            AnalyticsEvent.short_code,
            func.count().label("clicks"),
        )
        .join(ShortURL, ShortURL.id == AnalyticsEvent.url_id)
        .where(ShortURL.user_id == current_user_id)
        .group_by(AnalyticsEvent.short_code)
        .order_by(func.count().desc())
        .limit(10)
    )
    return {
        "total_clicks": total_clicks or 0,
        "top_links": [{"short_code": row[0], "clicks": row[1]} for row in top_links.all()],
    }


@app.get("/api/v1/analytics/{short_code}")
async def analytics_by_code(
    short_code: str,
    db: AsyncSession = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id),
) -> dict:
    owned_url = await db.scalar(
        select(ShortURL).where(ShortURL.short_code == short_code, ShortURL.user_id == current_user_id)
    )
    if not owned_url:
        return {"short_code": short_code, "total_clicks": 0, "countries": [], "devices": [], "referrers": []}

    total_clicks = await db.scalar(
        select(func.count()).select_from(AnalyticsEvent).where(AnalyticsEvent.short_code == short_code)
    )
    country_rows = await db.execute(
        select(
            AnalyticsEvent.country_code,
            func.count().label("clicks"),
        )
        .where(AnalyticsEvent.short_code == short_code)
        .group_by(AnalyticsEvent.country_code)
        .order_by(func.count().desc())
    )
    device_rows = await db.execute(
        select(
            AnalyticsEvent.device_type,
            func.count().label("clicks"),
        )
        .where(AnalyticsEvent.short_code == short_code)
        .group_by(AnalyticsEvent.device_type)
        .order_by(func.count().desc())
    )
    referrer_rows = await db.execute(
        select(
            AnalyticsEvent.referer,
            func.count().label("clicks"),
        )
        .where(AnalyticsEvent.short_code == short_code)
        .group_by(AnalyticsEvent.referer)
        .order_by(func.count().desc())
        .limit(10)
    )
    return {
        "short_code": short_code,
        "total_clicks": total_clicks or 0,
        "countries": [{"country_code": row[0] or "unknown", "clicks": row[1]} for row in country_rows.all()],
        "devices": [{"device_type": row[0] or "unknown", "clicks": row[1]} for row in device_rows.all()],
        "referrers": [{"referer": row[0] or "direct", "clicks": row[1]} for row in referrer_rows.all()],
    }
