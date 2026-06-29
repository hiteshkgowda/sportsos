"""
Exception hierarchy for SportsOS.

Layer rules:
  DomainException     — business-rule violations; raised in domain/
  ApplicationError    — use-case failures; raised in application/
  InfrastructureError — system failures; raised in infrastructure/

The interfaces layer catches these and translates to RFC 9457 Problem Details
via the exception handlers in app/interfaces/http/exception_handlers.py.

Error codes follow the pattern: <LAYER>_<DOMAIN>_<REASON>
  Examples: APP_ACTIVITY_NOT_FOUND, DOMAIN_COMPETITION_CAPACITY_EXCEEDED
            INFRA_PERSISTENCE_WRITE_FAILED, INFRA_EXTERNAL_STRIPE_UNAVAILABLE
"""

from __future__ import annotations

from http import HTTPStatus


# =============================================================================
# Base
# =============================================================================


class SportsOSError(Exception):
    """Root of the SportsOS exception hierarchy."""

    http_status: int = HTTPStatus.INTERNAL_SERVER_ERROR.value

    def __init__(
        self,
        message: str,
        code: str | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code or self.__class__.__name__

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r}, code={self.code!r})"


# =============================================================================
# Domain layer (invariant violations — business rules broken)
# =============================================================================


class DomainException(SportsOSError):
    """A business invariant was violated inside a domain aggregate or service."""

    http_status: int = HTTPStatus.UNPROCESSABLE_ENTITY.value


# =============================================================================
# Application layer (use-case failures — caller errors or state mismatches)
# =============================================================================


class ApplicationError(SportsOSError):
    """Base for all application-layer errors."""

    http_status: int = HTTPStatus.BAD_REQUEST.value


class NotFoundError(ApplicationError):
    """The requested resource does not exist in this scope."""

    http_status: int = HTTPStatus.NOT_FOUND.value

    def __init__(
        self,
        resource_type: str,
        resource_id: str,
        code: str | None = None,
    ) -> None:
        super().__init__(
            message=f"{resource_type} '{resource_id}' not found.",
            code=code or f"APP_{resource_type.upper()}_NOT_FOUND",
        )
        self.resource_type = resource_type
        self.resource_id = resource_id


class UnauthorizedError(ApplicationError):
    """Authentication is required or the provided credential is invalid."""

    http_status: int = HTTPStatus.UNAUTHORIZED.value

    def __init__(
        self,
        message: str = "Authentication required.",
        code: str = "APP_UNAUTHORIZED",
    ) -> None:
        super().__init__(message=message, code=code)


class ForbiddenError(ApplicationError):
    """
    The authenticated actor lacks the (Capability × Scope × Role) grant
    required for this operation.
    """

    http_status: int = HTTPStatus.FORBIDDEN.value

    def __init__(
        self,
        message: str = "You do not have permission to perform this action.",
        code: str = "APP_FORBIDDEN",
    ) -> None:
        super().__init__(message=message, code=code)


class ConflictError(ApplicationError):
    """
    The operation conflicts with current state
    (e.g., double-booking, duplicate registration, optimistic lock failure).
    """

    http_status: int = HTTPStatus.CONFLICT.value

    def __init__(
        self,
        message: str,
        code: str = "APP_CONFLICT",
    ) -> None:
        super().__init__(message=message, code=code)


class ValidationError(ApplicationError):
    """Input failed validation at the application-layer boundary."""

    http_status: int = HTTPStatus.UNPROCESSABLE_ENTITY.value

    def __init__(
        self,
        message: str,
        field: str | None = None,
        code: str = "APP_VALIDATION_ERROR",
    ) -> None:
        super().__init__(message=message, code=code)
        self.field = field


class RateLimitError(ApplicationError):
    """Too many requests from this actor or IP."""

    http_status: int = HTTPStatus.TOO_MANY_REQUESTS.value

    def __init__(
        self,
        message: str = "Rate limit exceeded. Please retry after a moment.",
        code: str = "APP_RATE_LIMIT_EXCEEDED",
        retry_after_seconds: int | None = None,
    ) -> None:
        super().__init__(message=message, code=code)
        self.retry_after_seconds = retry_after_seconds


# =============================================================================
# Infrastructure layer (system failures — I/O errors, external service failures)
# =============================================================================


class InfrastructureError(SportsOSError):
    """Base for all infrastructure-layer errors."""

    http_status: int = HTTPStatus.INTERNAL_SERVER_ERROR.value


class PersistenceError(InfrastructureError):
    """A database or storage operation failed."""

    def __init__(
        self,
        message: str,
        code: str = "INFRA_PERSISTENCE_FAILED",
    ) -> None:
        super().__init__(message=message, code=code)


class ExternalServiceError(InfrastructureError):
    """A call to an external system (payment, email, AI, SMS) failed."""

    def __init__(
        self,
        message: str,
        service: str,
        code: str | None = None,
    ) -> None:
        super().__init__(
            message=message,
            code=code or f"INFRA_EXTERNAL_{service.upper()}_FAILED",
        )
        self.service = service


class CacheError(InfrastructureError):
    """A Redis cache operation failed."""

    def __init__(
        self,
        message: str,
        code: str = "INFRA_CACHE_FAILED",
    ) -> None:
        super().__init__(message=message, code=code)


class EventDeliveryError(InfrastructureError):
    """An event handler raised an exception during in-process dispatch."""

    def __init__(
        self,
        message: str,
        event_name: str,
        code: str = "INFRA_EVENT_DELIVERY_FAILED",
    ) -> None:
        super().__init__(message=message, code=code)
        self.event_name = event_name
