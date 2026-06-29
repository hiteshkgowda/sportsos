"""
Request ID middleware.

Assigns a unique request_id to every incoming HTTP request and stamps
it onto:
  1. The structlog contextvars store (all log lines in this request carry it).
  2. The X-Request-ID response header.
  3. request.state.request_id (available to exception handlers and routes).

Correlation ID:
  If the caller sends an X-Correlation-ID header (e.g., from a saga
  coordinator or a frontend tracing system), that value is used as the
  correlation_id and propagated through all log lines and events.
  Otherwise, correlation_id defaults to the request_id.
"""

from __future__ import annotations

import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.shared.logging.logger import bind_request_context

_REQUEST_ID_HEADER = "X-Request-ID"
_CORRELATION_ID_HEADER = "X-Correlation-ID"


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Assigns a request ID and binds logging context for every request."""

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        request_id = str(uuid.uuid4())
        correlation_id = (
            request.headers.get(_CORRELATION_ID_HEADER)
            or request_id
        )

        # Make these available to route handlers and exception handlers.
        request.state.request_id = request_id
        request.state.correlation_id = correlation_id

        # Bind to structlog contextvars — all log lines in this task carry them.
        bind_request_context(
            request_id=request_id,
            correlation_id=correlation_id,
        )

        response = await call_next(request)

        response.headers[_REQUEST_ID_HEADER] = request_id
        response.headers[_CORRELATION_ID_HEADER] = correlation_id
        return response
