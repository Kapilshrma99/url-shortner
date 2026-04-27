import json

from aiokafka import AIOKafkaProducer

from backend.shared.config import settings


class KafkaPublisher:
    def __init__(self) -> None:
        self._producer: AIOKafkaProducer | None = None

    async def start(self) -> None:
        self._producer = AIOKafkaProducer(bootstrap_servers=settings.kafka_bootstrap_servers)
        await self._producer.start()

    async def stop(self) -> None:
        if self._producer:
            await self._producer.stop()

    async def publish(self, payload: dict) -> None:
        if not self._producer:
            return
        await self._producer.send_and_wait(
            settings.kafka_topic,
            json.dumps(payload).encode("utf-8"),
        )


kafka_publisher = KafkaPublisher()
