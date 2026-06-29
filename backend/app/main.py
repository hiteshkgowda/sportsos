"""
Application factory — the ASGI entry point for SportsOS.

Usage:
  uv run uvicorn app.main:app --reload          # development
  uv run uvicorn app.main:app --workers 4       # production (Gunicorn preferred)

The factory pattern (create_app()) makes the application testable —
tests import create_app() and mount it on an AsyncClient without starting
a real server.

Middleware stack (applied in reverse order — last registered runs first):
  1. TrustedHostMiddleware   — rejects Host header spoofing
  2. GZipMiddleware          — compresses responses ≥ 500 bytes
  3. CORSMiddleware          — handles CORS preflight + response headers
  4. SecurityHeadersMiddleware — OWASP headers on all responses
  5. TimingMiddleware        — X-Process-Time-Ms header + slow-request logging
  6. RequestIDMiddleware     — X-Request-ID + structlog context (innermost)

Exception handlers (registered after middleware):
  SportsOSError             → RFC 9457 problem detail
  DomainException           → RFC 9457 (422)
  HTTPException             → RFC 9457 passthrough
  RequestValidationError    → RFC 9457 (422)
  Exception (catch-all)     → RFC 9457 (500) with suppressed detail in prod
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

import structlog
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.exceptions import HTTPException

from app.container import Container
from app.interfaces.http.middleware.request_id import RequestIDMiddleware
from app.interfaces.http.middleware.security_headers import SecurityHeadersMiddleware
from app.interfaces.http.middleware.timing import TimingMiddleware
from app.interfaces.http.router import api_router
from app.shared.config.settings import Settings, get_settings
from app.shared.exceptions.base import DomainException, SportsOSError
from app.shared.exceptions.handlers import (
    domain_exception_handler,
    http_exception_handler,
    request_validation_exception_handler,
    sportsos_exception_handler,
    unhandled_exception_handler,
)
from app.shared.logging.logger import setup_logging

log = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan — manages startup and graceful shutdown.

    Startup:
      1. Configure structured logging.
      2. Initialize the DI container (creates DB engine, Redis pool).
      3. Wire DI container to interface modules.

    Shutdown:
      1. Shutdown DI resources (disposes DB engine, closes Redis pool).
    """
    settings: Settings = get_settings()
    setup_logging()

    log.info(
        "application_starting",
        app_name=settings.app_name,
        version=settings.app_version,
        env=settings.app_env,
    )

    container = Container()
    container.config.from_pydantic(settings)
    await container.init_resources()
    container.wire(modules=["app.interfaces.http.health"])

    # Attach container to app state for access in tests.
    app.state.container = container

    log.info("application_started", env=settings.app_env)

    yield

    log.info("application_shutting_down")
    await container.shutdown_resources()
    log.info("application_stopped")


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.
    Import and call this in tests to get a configured app instance.
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "SportsOS — AI-native Operating System for Community Sport. "
            "Error responses conform to RFC 9457 (application/problem+json)."
        ),
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        openapi_url="/openapi.json" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # ------------------------------------------------------------------
    # Middleware — registered in reverse execution order.
    # Outermost (first to run) = last to be added.
    # ------------------------------------------------------------------
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.api_trusted_hosts)
    app.add_middleware(GZipMiddleware, minimum_size=500)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.api_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Correlation-ID", "X-Process-Time-Ms"],
    )
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(TimingMiddleware)
    app.add_middleware(RequestIDMiddleware)  # innermost — runs first

    # ------------------------------------------------------------------
    # Exception handlers
    # ------------------------------------------------------------------
    app.add_exception_handler(SportsOSError, sportsos_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(DomainException, domain_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(HTTPException, http_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, request_validation_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_exception_handler)

    # ------------------------------------------------------------------
    # Routers
    # ------------------------------------------------------------------
    app.include_router(api_router, prefix=settings.api_prefix)

    return app


# ASGI application instance — referenced by uvicorn / gunicorn.
app = create_app()
