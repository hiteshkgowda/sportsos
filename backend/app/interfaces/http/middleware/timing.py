"""
Request timing middleware.

Measures wall-clock time for every request and:
  1. Adds an X-Process-Time-Ms response header.
  2. Emits a structured log line at DEBUG (fast) or INFO (slow) level.

The slow-request threshold is 1000ms — configurable.
"""

from __future__ import annotations

import time

import structlog
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

log = structlog.get_logger(__name__)

_SLOW_REQUEST_THRESHOLD_MS = 1_000


class TimingMiddleware(BaseHTTPMiddleware):
    """Measures and logs request processing time."""

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)

        response.headers["X-Process-Time-Ms"] = str(elapsed_ms)

        log_fn = log.warning if elapsed_ms >= _SLOW_REQUEST_THRESHOLD_MS else log.debug
        log_fn(
            "request_completed",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=elapsed_ms,
        )
        return response
