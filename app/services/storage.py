import json
import logging

import redis.asyncio as redis

from app.config import Settings
from app.schemas import Alert, Reading

log = logging.getLogger("smarthome.storage")

DEPENDENCY_UNAVAILABLE = "dependency unavailable"


class DependencyError(Exception):
    """Redis unavailable."""


class ReadingsStorage:
    def __init__(self, client: redis.Redis, settings: Settings) -> None:
        self._client = client
        self._readings_key = settings.readings_key
        self._alerts_key = settings.alerts_key

    async def ping(self) -> None:
        try:
            await self._client.ping()
        except Exception as exc:
            raise DependencyError from exc

    async def save_reading(self, reading: Reading) -> None:
        await self._push(self._readings_key, reading.model_dump())

    async def save_alert(self, alert: Alert) -> None:
        await self._push(self._alerts_key, alert.model_dump())

    async def list_alerts(self) -> list[Alert]:
        """oldest first"""
        try:
            raw = await self._client.lrange(self._alerts_key, 0, -1)
        except Exception as exc:
            raise DependencyError from exc
        return [Alert(**json.loads(item)) for item in raw]

    async def _push(self, key: str, item: dict) -> None:
        try:
            await self._client.rpush(key, json.dumps(item))
        except Exception as exc:
            raise DependencyError from exc
