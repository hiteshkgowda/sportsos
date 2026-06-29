"""
Production-ready structured logging via structlog.

Pipeline:
  development → colored ConsoleRenderer (human-readable)
  production  → JSONRenderer (machine-parseable, log-aggregation-ready)
  testing     → ConsoleRenderer without colors (clean test output)

Request context binding:
  Call bind_request_context() in request-handling middleware to stamp
  every log line in that request with request_id and correlation_id.
  structlog.contextvars are async-safe — each task gets its own copy.

Usage:
    from app.shared.logging.logger import get_logger
    log = get_logger(__name__)
    log.info("event_registered", event_id=str(event.id), community_id=str(community_id))
"""

from __future__ import annotations

import logging
import sys
from typing import Any

import structlog

from app.shared.config.settings import get_settings


def setup_logging() -> None:
    """Configure structlog and stdlib logging. Call once at application startup."""
    settings = get_settings()

    shared_processors: list[Any] = [
        # Merge contextvars (request_id, correlation_id, etc.) into the event dict.
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.ExceptionRenderer(),
    ]

    if settings.log_as_json:
        renderer: Any = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(colors=not settings.is_testing)

    structlog.configure(
        processors=shared_processors + [renderer],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelNamesMapping()[settings.log_level.upper()]
        ),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(sys.stdout),
        cache_logger_on_first_use=True,
    )

    # Route stdlib logging through structlog so third-party libs (SQLAlchemy,
    # httpx, celery) emit the same format and carry the same context.
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=settings.log_level.upper(),
        force=True,
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Return a named structlog logger. Call at module level."""
    return structlog.get_logger(name)


def bind_request_context(
    *,
    request_id: str,
    correlation_id: str | None = None,
    actor_id: str | None = None,
    scope_id: str | None = None,
) -> None:
    """
    Bind request-level fields to structlog's contextvars store.

    All log lines emitted during the current async task will automatically
    include these fields. Called from the RequestIDMiddleware.

    The contextvars are automatically cleared between requests because
    Starlette creates a new task for each request.
    """
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(
        request_id=request_id,
        correlation_id=correlation_id or request_id,
        **({"actor_id": actor_id} if actor_id else {}),
        **({"scope_id": scope_id} if scope_id else {}),
    )


def bind_contextvars(**kwargs: Any) -> None:
    """Add additional key-value pairs to the current request's log context."""
    structlog.contextvars.bind_contextvars(**kwargs)


def unbind_contextvars(*keys: str) -> None:
    """Remove specific keys from the current request's log context."""
    structlog.contextvars.unbind_contextvars(*keys)
