import asyncio
import json
import logging
from contextlib import suppress

from aiokafka.errors import KafkaConnectionError
from aiokafka.errors import KafkaError

from aiokafka import AIOKafkaConsumer
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from backend.shared.config import settings
from backend.shared.database import AsyncSessionLocal
from backend.shared.models import AnalyticsEvent, Base, ShortURL


class AnalyticsConsumer:
    def __init__(self) -> None:
        self.consumer: AIOKafkaConsumer | None = None
        self.logger = logging.getLogger(__name__)

    async def start(self) -> None:
        self.consumer = AIOKafkaConsumer(
            settings.kafka_topic,
            bootstrap_servers=settings.kafka_bootstrap_servers,
            group_id="analytics-consumer-group",
            auto_offset_reset="earliest",
        )
        last_error: Exception | None = None
        for attempt in range(1, 11):
            try:
                await self.consumer.start()
                break
            except (KafkaConnectionError, KafkaError) as exc:
                last_error = exc
                self.logger.warning(
                    "Kafka is not ready yet for topic %s at %s (attempt %s/10): %s",
                    settings.kafka_topic,
                    settings.kafka_bootstrap_servers,
                    attempt,
                    exc,
                )
                await self.stop()
                self.consumer = AIOKafkaConsumer(
                    settings.kafka_topic,
                    bootstrap_servers=settings.kafka_bootstrap_servers,
                    group_id="analytics-consumer-group",
                    auto_offset_reset="earliest",
                )
                await asyncio.sleep(min(attempt, 5))
        else:
            raise RuntimeError(
                f"Unable to connect to Kafka at {settings.kafka_bootstrap_servers} after multiple attempts"
            ) from last_error

        async with AsyncSessionLocal() as session:
            async with session.bind.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)

    async def stop(self) -> None:
        if self.consumer:
            with suppress(Exception):
                await self.consumer.stop()
            self.consumer = None

    async def run(self) -> None:
        if not self.consumer:
            return
        async for message in self.consumer:
            payload = json.loads(message.value.decode("utf-8"))
            async with AsyncSessionLocal() as session:
                await self._save_event(session, payload)

    async def _save_event(self, db: AsyncSession, payload: dict) -> None:
        db.add(AnalyticsEvent(**payload))
        await db.execute(
            update(ShortURL)
            .where(ShortURL.id == payload["url_id"])
            .values(click_count=ShortURL.click_count + 1)
        )
        await db.commit()


analytics_consumer = AnalyticsConsumer()
