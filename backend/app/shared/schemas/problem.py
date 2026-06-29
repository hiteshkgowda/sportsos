"""
RFC 9457 Problem Details for HTTP APIs.

https://www.rfc-editor.org/rfc/rfc9457

Every error response from the SportsOS API uses this schema. It replaces
ad-hoc error payloads with a registered, extensible standard. Clients can
detect errors by Content-Type: application/problem+json.

Standard fields:
  type     — URI reference identifying the problem type. "about:blank"
              for generic HTTP errors without a specific problem page.
  title    — Human-readable short summary of the problem type.
              Does NOT vary between occurrences of the same problem type.
  status   — HTTP status code (mirrors the HTTP response status).
  detail   — Human-readable explanation specific to this occurrence.
  instance — URI reference to the specific occurrence. Omitted if unknown.

SportsOS extensions:
  code     — Machine-readable error code. Stable across API versions.
             Pattern: <LAYER>_<DOMAIN>_<REASON> (all caps, underscores).
  trace_id — Correlation ID from the request context. Use this to find
             the server-side log trace for this exact request.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ProblemDetail(BaseModel):
    """RFC 9457 Problem Details response body."""

    model_config = {"populate_by_name": True}

    type: str = Field(
        default="about:blank",
        description="URI identifying the problem type.",
        examples=["about:blank", "https://sportsos.app/problems/not-found"],
    )
    title: str = Field(
        description="Short, human-readable summary of the problem type.",
        examples=["Not Found", "Forbidden", "Validation Error"],
    )
    status: int = Field(
        description="HTTP status code.",
        examples=[400, 403, 404, 409, 422, 500],
    )
    detail: str = Field(
        description="Human-readable explanation of this specific occurrence.",
        examples=["Community 'abc-123' not found."],
    )
    instance: str | None = Field(
        default=None,
        description="URI reference to this specific occurrence.",
        examples=["/api/v1/communities/abc-123"],
    )
    code: str = Field(
        description="Machine-readable error code. Stable across API versions.",
        examples=["APP_COMMUNITY_NOT_FOUND", "APP_FORBIDDEN", "APP_VALIDATION_ERROR"],
    )
    trace_id: str | None = Field(
        default=None,
        description="Correlation ID linking this error to the server log trace.",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "type": "about:blank",
                    "title": "Not Found",
                    "status": 404,
                    "detail": "Community 'abc-123' not found.",
                    "instance": "/api/v1/communities/abc-123",
                    "code": "APP_COMMUNITY_NOT_FOUND",
                    "trace_id": "01HXYZ...",
                }
            ]
        }
    }
