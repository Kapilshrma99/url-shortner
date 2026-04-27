from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.shared.config import settings
from backend.shared.models import Base, ShortURL
from backend.shared.redis_client import redis_client
from backend.shared.security import is_malicious_url, is_valid_alias, normalize_url
from backend.shared.utils.base62 import encode_base62


class URLService:
    @staticmethod
    async def bootstrap(db: AsyncSession) -> None:
        async with db.bind.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    @staticmethod
    async def create_url(
        db: AsyncSession,
        user_id: int,
        original_url: str,
        custom_alias: str | None,
        expires_at: datetime | None,
        redirect_type: int,
        title: str | None,
    ) -> ShortURL:
        normalized = normalize_url(original_url)
        if is_malicious_url(normalized):
            raise ValueError("URL blocked by abuse filter")

        short_code = custom_alias or f"tmp-{uuid4().hex}"
        if custom_alias:
            if not is_valid_alias(custom_alias):
                raise ValueError("Custom alias must be 3-32 chars: letters, numbers, _ or -")
            existing = await db.scalar(select(ShortURL).where(ShortURL.short_code == custom_alias))
            if existing:
                raise ValueError("Custom alias already taken")

        url = ShortURL(
            user_id=user_id,
            original_url=original_url,
            normalized_url=normalized,
            short_code=short_code,
            custom_alias=bool(custom_alias),
            expires_at=expires_at,
            redirect_type=redirect_type,
            title=title,
        )
        db.add(url)
        await db.flush()

        if not custom_alias:
            url.short_code = encode_base62(url.id)

        await db.commit()
        await db.refresh(url)
        await URLService.cache_url(url)
        return url

    @staticmethod
    async def list_urls(db: AsyncSession, user_id: int) -> list[ShortURL]:
        result = await db.scalars(
            select(ShortURL).where(ShortURL.user_id == user_id).order_by(ShortURL.created_at.desc())
        )
        return list(result.all())

    @staticmethod
    async def get_url(db: AsyncSession, url_id: int, user_id: int) -> ShortURL | None:
        return await db.scalar(select(ShortURL).where(ShortURL.id == url_id, ShortURL.user_id == user_id))

    @staticmethod
    async def update_url(db: AsyncSession, url: ShortURL, payload: dict) -> ShortURL:
        for key, value in payload.items():
            if value is not None:
                setattr(url, key, value)
        await db.commit()
        await db.refresh(url)
        await URLService.cache_url(url)
        return url

    @staticmethod
    async def cache_url(url: ShortURL) -> None:
        ttl = 3600
        if url.expires_at:
            remaining = int((url.expires_at - datetime.now(timezone.utc)).total_seconds())
            ttl = max(60, remaining)
        await redis_client.hset(
            f"url:{url.short_code}",
            mapping={
                "target_url": url.original_url,
                "is_active": str(url.is_active).lower(),
                "expires_at": url.expires_at.isoformat() if url.expires_at else "",
                "redirect_type": str(url.redirect_type),
                "is_flagged": str(url.is_flagged).lower(),
                "url_id": str(url.id),
            },
        )
        await redis_client.expire(f"url:{url.short_code}", ttl)

    @staticmethod
    def to_response(url: ShortURL) -> dict:
        return {
            "id": url.id,
            "short_code": url.short_code,
            "original_url": url.original_url,
            "short_url": f"{settings.public_api_base}/{url.short_code}",
            "title": url.title,
            "expires_at": url.expires_at,
            "redirect_type": url.redirect_type,
            "is_active": url.is_active,
            "click_count": url.click_count,
            "created_at": url.created_at,
        }
