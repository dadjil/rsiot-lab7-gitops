from os import environ

from fastapi import APIRouter, Request

from app.services import metrics
from app.version import payload

router = APIRouter(tags=["health"])


@router.get("/ready")
async def ready(request: Request) -> dict:
    await request.app.state.storage.ping()
    metrics.set_gauge("smarthome_dependency_up", 1)
    return {"status": "ok"}


@router.get("/live")
async def live(request: Request) -> dict:
    return {"status": "ok"}


@router.get("/version")
async def version() -> dict:
    return payload(environ.get("APP_VERSION", "dev"))
