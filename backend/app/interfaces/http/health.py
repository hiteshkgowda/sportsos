"""
Health check endpoint — /health

Used by:
  - Docker HEALTHCHECK (docker-compose.yml)
  - Load balancer target group health checks
  - Kubernetes liveness + readiness probes

Returns 200 + HealthResponse when all critical dependencies are reachable.
Returns 503 when any critical dependency (Postgres, Redis) is unavailable.

This is infrastructure — it does not touch business logic or bounded contexts.
"""

from __future__ import annotations

from http import HTTPStatus

import structlog
from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from redis.asyncio.client import Redis as RedisClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.container import Container
from app.shared.config.settings import Settings, get_settings
from app.shared.schemas.response import HealthResponse

log = structlog.get_logger(__name__)

router = APIRouter(tags=["infrastructure"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description=(
        "Returns 200 when all critical dependencies are healthy. "
        "Returns 503 when any critical dependency is unavailable."
    ),
    include_in_schema=True,
)
@inject
async def health_check(
    session_factory: async_sessionmaker[AsyncSession] = Depends(
        Provide[Container.db_session_factory]
    ),
    redis: RedisClient = Depends(Provide[Container.redis_client]),
    settings: Settings = Depends(get_settings),
) -> JSONResponse:
    checks: dict[str, str] = {}
    healthy = True

    # Check Postgres
    try:
        async with session_factory() as session:
            await session.execute(text("SELECT 1"))
        checks["postgres"] = "ok"
    except Exception as exc:
        log.error("health_check_postgres_failed", error=str(exc))
        checks["postgres"] = "unavailable"
        healthy = False

    # Check Redis
    try:
        await redis.ping()
        checks["redis"] = "ok"
    except Exception as exc:
        log.error("health_check_redis_failed", error=str(exc))
        checks["redis"] = "unavailable"
        healthy = False

    body = HealthResponse(
        status="healthy" if healthy else "degraded",
        version=settings.app_version,
        environment=settings.app_env,
        checks=checks,
    )
    status_code = HTTPStatus.OK if healthy else HTTPStatus.SERVICE_UNAVAILABLE
    return JSONResponse(status_code=status_code.value, content=body.model_dump())
