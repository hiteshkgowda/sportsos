"""
Standard paginated and envelope response schemas.

All list endpoints return a PaginatedResponse. Single-resource endpoints
return the resource model directly (no envelope needed per REST conventions).
"""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard pagination envelope for list responses."""

    items: list[T] = Field(description="The page of results.")
    total: int = Field(description="Total number of results across all pages.")
    page: int = Field(description="Current page number (1-indexed).")
    page_size: int = Field(description="Number of items per page.")
    has_next: bool = Field(description="Whether there is a next page.")
    has_prev: bool = Field(description="Whether there is a previous page.")

    @classmethod
    def of(
        cls,
        items: list[T],
        total: int,
        page: int,
        page_size: int,
    ) -> "PaginatedResponse[T]":
        return cls(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            has_next=(page * page_size) < total,
            has_prev=page > 1,
        )


class HealthResponse(BaseModel):
    """Response schema for the /health endpoint."""

    status: str = Field(examples=["healthy", "degraded"])
    version: str = Field(examples=["0.1.0"])
    environment: str = Field(examples=["production", "development"])
    checks: dict[str, str] = Field(
        default_factory=dict,
        description="Per-dependency health check results.",
        examples=[{"postgres": "ok", "redis": "ok"}],
    )
