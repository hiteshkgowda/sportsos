"""
Security headers middleware.

Adds OWASP-recommended security headers to every HTTP response.
These are defence-in-depth headers — they do not replace backend
authorization checks but protect browsers from common attacks.

Headers applied:
  X-Content-Type-Options  — prevent MIME-type sniffing
  X-Frame-Options         — prevent clickjacking (deny framing)
  Referrer-Policy         — limit referrer leakage on cross-origin requests
  Permissions-Policy      — disable browser features not needed by this API
  Cache-Control           — API responses must not be cached by default

Content-Security-Policy is intentionally omitted here — it belongs on the
frontend's Next.js server-side headers (next.config.ts), not the API.

Strict-Transport-Security (HSTS) is set only in production because dev uses
plain HTTP. TLS termination in production happens at the load balancer, which
should set HSTS directly.
"""

from __future__ import annotations

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.shared.config.settings import get_settings


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Applies OWASP security headers to all responses."""

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        response = await call_next(request)

        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=(self), payment=()"
        )
        response.headers["Cache-Control"] = "no-store"

        settings = get_settings()
        if settings.is_production:
            response.headers["Strict-Transport-Security"] = (
                "max-age=63072000; includeSubDomains; preload"
            )

        return response
