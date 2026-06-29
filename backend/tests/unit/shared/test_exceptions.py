"""
Unit tests for the SportsOS exception hierarchy.
"""

from __future__ import annotations

import pytest

from app.shared.exceptions.base import (
    ApplicationError,
    CacheError,
    ConflictError,
    DomainException,
    EventDeliveryError,
    ExternalServiceError,
    ForbiddenError,
    InfrastructureError,
    NotFoundError,
    PersistenceError,
    RateLimitError,
    SportsOSError,
    UnauthorizedError,
    ValidationError,
)


class TestExceptionHierarchy:
    def test_not_found_is_application_error(self) -> None:
        exc = NotFoundError("Community", "abc-123")
        assert isinstance(exc, ApplicationError)
        assert isinstance(exc, SportsOSError)

    def test_not_found_message_and_code(self) -> None:
        exc = NotFoundError("Community", "abc-123")
        assert "abc-123" in exc.message
        assert "Community" in exc.message
        assert exc.code == "APP_COMMUNITY_NOT_FOUND"

    def test_not_found_resource_attributes(self) -> None:
        exc = NotFoundError("Tournament", "t-456")
        assert exc.resource_type == "Tournament"
        assert exc.resource_id == "t-456"

    def test_unauthorized_defaults(self) -> None:
        exc = UnauthorizedError()
        assert exc.http_status == 401
        assert exc.code == "APP_UNAUTHORIZED"

    def test_forbidden_defaults(self) -> None:
        exc = ForbiddenError()
        assert exc.http_status == 403
        assert exc.code == "APP_FORBIDDEN"

    def test_conflict_error(self) -> None:
        exc = ConflictError("Slot already booked.")
        assert exc.http_status == 409
        assert exc.code == "APP_CONFLICT"

    def test_validation_error_with_field(self) -> None:
        exc = ValidationError("Email is invalid.", field="email")
        assert exc.http_status == 422
        assert exc.field == "email"

    def test_rate_limit_error(self) -> None:
        exc = RateLimitError(retry_after_seconds=60)
        assert exc.http_status == 429
        assert exc.retry_after_seconds == 60

    def test_external_service_error_code(self) -> None:
        exc = ExternalServiceError("Stripe down", service="stripe")
        assert exc.service == "stripe"
        assert exc.code == "INFRA_EXTERNAL_STRIPE_FAILED"

    def test_persistence_error(self) -> None:
        exc = PersistenceError("write failed")
        assert isinstance(exc, InfrastructureError)
        assert exc.http_status == 500

    def test_cache_error(self) -> None:
        exc = CacheError("Redis timeout")
        assert isinstance(exc, InfrastructureError)
        assert exc.code == "INFRA_CACHE_FAILED"

    def test_event_delivery_error(self) -> None:
        exc = EventDeliveryError("handler blew up", event_name="CommunityCreated")
        assert exc.event_name == "CommunityCreated"
        assert exc.code == "INFRA_EVENT_DELIVERY_FAILED"

    def test_domain_exception_is_separate_from_application_error(self) -> None:
        domain_exc = DomainException("invariant violated")
        assert not isinstance(domain_exc, ApplicationError)
        assert isinstance(domain_exc, SportsOSError)
        assert domain_exc.http_status == 422
