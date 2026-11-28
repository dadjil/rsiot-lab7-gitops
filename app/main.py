import logging
import time
from contextlib import asynccontextmanager

import redis.asyncio as redis
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.routers import health, metrics, readings
from app.services import metrics as metrics_store
from app.services.storage import DEPENDENCY_UNAVAILABLE, DependencyError, ReadingsStorage

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
log = logging.getLogger("smarthome")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    log.info(
        "start STU_ID=%s STU_VARIANT=%s threshold=%s redis_url=%s",
        settings.stu_id, settings.stu_variant, settings.temp_threshold, settings.redis_url,
    )
    client = redis.from_url(settings.redis_url, decode_responses=True)
    app.state.storage = ReadingsStorage(client, settings)
    yield
    try:
        await client.aclose()
    except Exception:
        pass
    log.info("graceful shutdown complete")


app = FastAPI(title="SmartHome", lifespan=lifespan)


@app.middleware("http")
async def observe_requests(request: Request, call_next):
    started = time.perf_counter()
    route = request.scope.get("route")
    path = getattr(route, "path", None) or request.url.path
    try:
        response = await call_next(request)
    except Exception:
        metrics_store.inc(
            "smarthome_http_requests_total",
            method=request.method, path=path, status="500",
        )
        raise
    duration_ms = (time.perf_counter() - started) * 1000
    metrics_store.inc(
        "smarthome_http_requests_total",
        method=request.method, path=path, status=str(response.status_code),
    )
    metrics_store.add("smarthome_http_request_duration_ms_sum", duration_ms, method=request.method, path=path)
    metrics_store.inc("smarthome_http_request_duration_ms_count", method=request.method, path=path)
    log.info(
        "http method=%s path=%s status=%s duration_ms=%.1f",
        request.method, path, response.status_code, duration_ms,
    )
    return response


@app.exception_handler(DependencyError)
async def dependency_unavailable(_: Request, __: DependencyError) -> JSONResponse:
    metrics_store.inc("smarthome_dependency_errors_total")
    metrics_store.set_gauge("smarthome_dependency_up", 0)
    log.warning("dependency unavailable, answering 503")
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"detail": DEPENDENCY_UNAVAILABLE},
    )


app.include_router(health.router)
app.include_router(readings.router)
app.include_router(metrics.router)
