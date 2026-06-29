# shared/schemas/

**Owner:** Backend
**Purpose:** Shared Pydantic response schemas used across all bounded contexts.

## Files

| File | Purpose |
|------|---------|
| `problem.py` | `ProblemDetail` — RFC 9457 Problem Details response schema. Used by all error responses. Content-Type: `application/problem+json`. |
| `response.py` | `PaginatedResponse[T]` — standard pagination envelope for list endpoints. `HealthResponse` — `/health` response schema. |

## Rules

- Schemas in this package are **generic** — no domain-specific fields.
- Domain-specific request/response schemas live in `app/interfaces/http/<context>/schemas.py`.
- All API errors MUST use `ProblemDetail` — no ad-hoc error shapes.
- All list endpoints MUST return `PaginatedResponse[T]`.
