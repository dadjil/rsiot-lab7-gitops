import logging
import time
import uuid

from fastapi import APIRouter, Request, status

from app.config import get_settings
from app.schemas import Alert, Reading, ReadingIn
from app.services import metrics
from app.services.storage import ReadingsStorage

log = logging.getLogger("smarthome.readings")

router = APIRouter(tags=["readings"])


@router.post("/readings", status_code=status.HTTP_201_CREATED)
async def create_reading(payload: ReadingIn, request: Request) -> dict:
    storage: ReadingsStorage = request.app.state.storage
    settings = get_settings()

    reading = Reading(
        id=str(uuid.uuid4()),
        ts=time.time(),
        **payload.model_dump(),
    )
    await storage.save_reading(reading)
    metrics.inc("smarthome_readings_total", device_id=reading.device_id)
    log.info("reading accepted device_id=%s value=%s", reading.device_id, reading.value)

    alert = None
    if reading.value > settings.temp_threshold:
        alert = Alert(
            id=str(uuid.uuid4()),
            reading_id=reading.id,
            device_id=reading.device_id,
            value=reading.value,
            threshold=settings.temp_threshold,
            ts=reading.ts,
        )
        await storage.save_alert(alert)
        metrics.inc("smarthome_alerts_total", device_id=alert.device_id)
        log.info(
            "alert created device_id=%s value=%s threshold=%s",
            alert.device_id, alert.value, alert.threshold,
        )

    return {
        "reading": reading.model_dump(),
        "alert": alert.model_dump() if alert else None,
    }


@router.get("/alerts")
async def list_alerts(request: Request) -> list[Alert]:
    storage: ReadingsStorage = request.app.state.storage
    return await storage.list_alerts()
