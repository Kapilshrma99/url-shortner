import asyncio
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from user_agents import parse as parse_ua

from backend.shared.config import settings
from backend.shared.kafka import kafka_publisher
from backend.shared.models import ShortURL
from backend.shared.redis_client import redis_client
from backend.shared.security import hash_ip


class RedirectService:
    @staticmethod
    async def resolve(short_code: str, db: AsyncSession) -> dict | None:
        cached = await RedirectService._cache_get(short_code)
        if cached:
            return cached

        if await RedirectService._negative_cache_exists(short_code):
            return None

        url = await db.scalar(select(ShortURL).where(ShortURL.short_code == short_code))
        if not url:
            await RedirectService._negative_cache_set(short_code)
            return None

        data = {
            "target_url": url.original_url,
            "is_active": str(url.is_active).lower(),
            "expires_at": url.expires_at.isoformat() if url.expires_at else "",
            "redirect_type": str(url.redirect_type),
            "is_flagged": str(url.is_flagged).lower(),
            "url_id": str(url.id),
        }
        await RedirectService._cache_set(short_code, data)
        return data

    @staticmethod
    async def _cache_get(short_code: str) -> dict | None:
        try:
            return await redis_client.hgetall(f"url:{short_code}")
        except Exception:  # noqa: BLE001
            return None

    @staticmethod
    async def _cache_set(short_code: str, payload: dict) -> None:
        try:
            await redis_client.hset(f"url:{short_code}", mapping=payload)
            await redis_client.expire(f"url:{short_code}", settings.redirect_cache_ttl_seconds)
        except Exception:  # noqa: BLE001
            return

    @staticmethod
    async def _negative_cache_exists(short_code: str) -> bool:
        try:
            return bool(await redis_client.exists(f"url:missing:{short_code}"))
        except Exception:  # noqa: BLE001
            return False

    @staticmethod
    async def _negative_cache_set(short_code: str) -> None:
        try:
            await redis_client.setex(
                f"url:missing:{short_code}",
                settings.negative_cache_ttl_seconds,
                "1",
            )
        except Exception:  # noqa: BLE001
            return

    @staticmethod
    def is_expired(expires_at: str) -> bool:
        if not expires_at:
            return False
        return datetime.fromisoformat(expires_at) < datetime.now(timezone.utc)

    @staticmethod
    def queue_click(
        short_code: str,
        payload: dict,
        user_agent: str | None,
        referer: str | None,
        client_ip: str | None,
    ) -> None:
        asyncio.create_task(
            RedirectService._publish_click_safe(
                short_code=short_code,
                payload=payload,
                user_agent=user_agent,
                referer=referer,
                client_ip=client_ip,
            )
        )

    @staticmethod
    async def _publish_click_safe(
        short_code: str,
        payload: dict,
        user_agent: str | None,
        referer: str | None,
        client_ip: str | None,
    ) -> None:
        try:
            await RedirectService.publish_click(
                short_code=short_code,
                payload=payload,
                user_agent=user_agent,
                referer=referer,
                client_ip=client_ip,
            )
        except Exception:  # noqa: BLE001
            return

    @staticmethod
    async def publish_click(
        short_code: str,
        payload: dict,
        user_agent: str | None,
        referer: str | None,
        client_ip: str | None,
    ) -> None:
        agent = parse_ua(user_agent or "")
        await kafka_publisher.publish(
            {
                "url_id": int(payload["url_id"]),
                "short_code": short_code,
                "ip_hash": hash_ip(client_ip),
                "country_code": "unknown",
                "region": "unknown",
                "city": "unknown",
                "referer": referer,
                "user_agent": user_agent,
                "device_type": "mobile" if agent.is_mobile else "desktop",
                "os_name": agent.os.family,
                "browser_name": agent.browser.family,
                "bot_detected": agent.is_bot,
            }
        )
        try:
            await redis_client.incr(f"metrics:clicks:{payload['url_id']}")
            await redis_client.expire(f"metrics:clicks:{payload['url_id']}", settings.redirect_cache_ttl_seconds)
        except Exception:  # noqa: BLE001
            return
