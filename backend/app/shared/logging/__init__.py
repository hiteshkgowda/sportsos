"""
Structured logging setup.

Provides get_logger() which returns a logger pre-configured for
structured output (JSON in production, human-readable in development).
Every log entry carries the correlation context (correlation_id,
actor_id, scope_id) so a business process is traceable end-to-end
across modules and sagas.

Usage:
    from app.shared.logging import get_logger
    logger = get_logger(__name__)
    logger.info("EventPublished", community_id=str(event.scope_id))
"""

from app.shared.logging.logger import get_logger, setup_logging

__all__ = ["get_logger", "setup_logging"]
