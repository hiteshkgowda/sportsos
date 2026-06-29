# interfaces/http/middleware/

**Owner:** Backend / Security
**Purpose:** ASGI middleware applied to every HTTP request.

## Middleware stack

Registered in `app/main.py`. Middleware executes in reverse registration order (last added = first to run):

| Execution order | Class | Purpose |
|----------------|-------|---------|
| 1st (innermost) | `RequestIDMiddleware` | Assigns `request_id`, binds structlog contextvars |
| 2nd | `TimingMiddleware` | Measures and logs request duration |
| 3rd | `SecurityHeadersMiddleware` | OWASP headers (X-Frame-Options, etc.) |
| 4th | `CORSMiddleware` | Cross-origin request handling (FastAPI built-in) |
| 5th | `GZipMiddleware` | Response compression ≥ 500 bytes (FastAPI built-in) |
| 6th (outermost) | `TrustedHostMiddleware` | Rejects Host header spoofing (FastAPI built-in) |

## Files

| File | Purpose |
|------|---------|
| `request_id.py` | UUID request ID; X-Request-ID + X-Correlation-ID headers; structlog context binding |
| `timing.py` | X-Process-Time-Ms header; slow-request warning at ≥ 1000ms |
| `security_headers.py` | X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy, Cache-Control, HSTS (production only) |

## Adding middleware

Add new middleware to this package and register it in `app/main.py`. Consider the execution order carefully — request ID binding must run first so all subsequent middleware and handlers can access it.
