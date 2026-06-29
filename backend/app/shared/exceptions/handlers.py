"""
FastAPI exception handlers — translate SportsOS exceptions to RFC 9457 responses.

Registered in app/main.py via app.add_exception_handler(...).

Translation map:
  DomainException       → 422 Unprocessable Entity
  NotFoundError         → 404 Not Found
  UnauthorizedError     → 401 Unauthorized
  ForbiddenError        → 403 Forbidden
  ConflictError         → 409 Conflict
  ValidationError       → 422 Unprocessable Entity
  RateLimitError        → 429 Too Many Requests
  InfrastructureError   → 500 Internal Server Error (detail suppressed in prod)
  RequestValidationError → 422 (FastAPI/Pydantic input validation)
  HTTPException          → passthrough with RFC 9457 body
  Exception (catch-all) → 500 Internal Server Error
"""

from __future__ import annotations

import structlog
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.shared.exceptions.base import (
    ApplicationError,
    DomainException,
    InfrastructureError,
    SportsOSError,
)
from app.shared.schemas.problem import ProblemDetail

log = structlog.get_logger(__name__)

_PROBLEM_CONTENT_TYPE = "application/problem+json"


def _make_problem(
    *,
    status: int,
    title: str,
    detail: str,
    code: str,
    instance: str | None = None,
    trace_id: str | None = None,
) -> JSONResponse:
    body = ProblemDetail(
        status=status,
        title=title,
        detail=detail,
        code=code,
        instance=instance,
        trace_id=trace_id,
    )
    return JSONResponse(
        status_code=status,
        content=body.model_dump(exclude_none=True),
        media_type=_PROBLEM_CONTENT_TYPE,
    )


def _get_trace_id(request: Request) -> str | None:
    return request.state.request_id if hasattr(request.state, "request_id") else None


async def sportsos_exception_handler(request: Request, exc: SportsOSError) -> JSONResponse:
    """Handles all SportsOS application and infrastructure exceptions."""
    from http import HTTPStatus

    trace_id = _get_trace_id(request)
    status = exc.http_status

    if isinstance(exc, InfrastructureError):
        # Do not leak internal details in production.
        from app.shared.config.settings import get_settings
        settings = get_settings()
        detail = exc.message if not settings.is_production else "An internal error occurred."
        log.error(
            "infrastructure_error",
            error_code=exc.code,
            error=exc.message,
            trace_id=trace_id,
        )
    else:
        detail = exc.message
        log.warning(
            "application_error",
            error_code=exc.code,
            error=exc.message,
            trace_id=trace_id,
        )

    try:
        http_status = HTTPStatus(status)
        title = http_status.phrase
    except ValueError:
        title = "Error"

    return _make_problem(
        status=status,
        title=title,
        detail=detail,
        code=exc.code,
        instance=str(request.url.path),
        trace_id=trace_id,
    )


async def domain_exception_handler(request: Request, exc: DomainException) -> JSONResponse:
    """Handles domain invariant violations — these are always safe to surface."""
    trace_id = _get_trace_id(request)
    log.info(
        "domain_invariant_violation",
        error_code=exc.code,
        error=exc.message,
        trace_id=trace_id,
    )
    return _make_problem(
        status=exc.http_status,
        title="Business Rule Violation",
        detail=exc.message,
        code=exc.code,
        instance=str(request.url.path),
        trace_id=trace_id,
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Wrap Starlette HTTPException in RFC 9457 format."""
    from http import HTTPStatus as HS

    trace_id = _get_trace_id(request)
    try:
        phrase = HS(exc.status_code).phrase
    except ValueError:
        phrase = "HTTP Error"

    code = f"HTTP_{exc.status_code}"
    detail = str(exc.detail) if exc.detail else phrase

    return _make_problem(
        status=exc.status_code,
        title=phrase,
        detail=detail,
        code=code,
        instance=str(request.url.path),
        trace_id=trace_id,
    )


async def request_validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Translate Pydantic v2 validation errors to RFC 9457."""
    trace_id = _get_trace_id(request)
    errors = exc.errors()
    # Surface the first error's location and message as the primary detail.
    first = errors[0] if errors else {}
    loc = " → ".join(str(p) for p in first.get("loc", []))
    msg = first.get("msg", "Invalid input.")
    detail = f"{loc}: {msg}" if loc else msg

    log.info(
        "request_validation_failed",
        error_count=len(errors),
        first_error=first,
        trace_id=trace_id,
    )

    return _make_problem(
        status=422,
        title="Unprocessable Entity",
        detail=detail,
        code="APP_REQUEST_VALIDATION_ERROR",
        instance=str(request.url.path),
        trace_id=trace_id,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Last-resort handler — catches all otherwise unhandled exceptions."""
    trace_id = _get_trace_id(request)
    log.exception(
        "unhandled_exception",
        exc_info=exc,
        trace_id=trace_id,
        path=str(request.url.path),
    )
    return _make_problem(
        status=500,
        title="Internal Server Error",
        detail="An unexpected error occurred. Please try again or contact support.",
        code="INTERNAL_SERVER_ERROR",
        instance=str(request.url.path),
        trace_id=trace_id,
    )
