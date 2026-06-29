"""
Common platform types used across all bounded contexts.

These are purely structural — no business logic.
"""

from __future__ import annotations

import uuid
from typing import NewType

# Strongly-typed IDs for common concepts.
# Bounded contexts define their own by subclassing EntityId in shared/domain/base.py.
# These NewTypes provide additional clarity in function signatures.
UserId = NewType("UserId", str)
CommunityId = NewType("CommunityId", str)
ClubId = NewType("ClubId", str)
TeamId = NewType("TeamId", str)
EventId = NewType("EventId", str)
TournamentId = NewType("TournamentId", str)
VenueId = NewType("VenueId", str)
PaymentId = NewType("PaymentId", str)

# Correlation / causation IDs for event envelope and logging.
CorrelationId = NewType("CorrelationId", str)
CausationId = NewType("CausationId", str)


def new_correlation_id() -> CorrelationId:
    """Generate a new correlation ID for a business process."""
    return CorrelationId(str(uuid.uuid4()))


def new_causation_id() -> CausationId:
    """Generate a new causation ID for an event or command."""
    return CausationId(str(uuid.uuid4()))
