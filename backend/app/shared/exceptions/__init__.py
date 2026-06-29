"""
Platform-wide exception hierarchy.

                 BaseError (SportsOSError)
                 /          |          \\
        DomainError   ApplicationError   InfrastructureError
         /                 |                    \\
  [per-context     [NotFound, Conflict,     [ExternalServiceError,
  exceptions in     Unauthorized,            PersistenceError, ...]
  domain/*/         ValidationError, ...]
  exceptions.py]

The interfaces layer (HTTP) translates these to appropriate HTTP status codes:
  DomainException           → 422 (business rule violation)
  NotFoundError             → 404
  UnauthorizedError         → 401
  ForbiddenError            → 403
  ConflictError             → 409
  ValidationError           → 400
  InfrastructureError       → 500 (with safe, non-leaking error message)
"""

from app.shared.exceptions.base import (
    ApplicationError,
    ConflictError,
    ExternalServiceError,
    ForbiddenError,
    InfrastructureError,
    NotFoundError,
    PersistenceError,
    SportsOSError,
    UnauthorizedError,
    ValidationError,
)

__all__ = [
    "SportsOSError",
    "ApplicationError",
    "InfrastructureError",
    "NotFoundError",
    "UnauthorizedError",
    "ForbiddenError",
    "ConflictError",
    "ValidationError",
    "ExternalServiceError",
    "PersistenceError",
]
