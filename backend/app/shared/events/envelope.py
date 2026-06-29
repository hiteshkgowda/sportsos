"""
IntegrationEvent — the published-language event for cross-context communication.

Distinct from DomainEvent (domain-model.md §6 / architecture.md §6.1):
  DomainEvent      — a fact within a single context; may be fine-grained
                     and evolve freely.
  IntegrationEvent — the published contract between contexts; evolved
                     conservatively (new optional fields only; breaking
                     changes get a new version).

IntegrationEvents carry the full standard envelope from event-storming.md §7
plus a payload dict. The payload is the minimal, domain-meaningful fact —
no infrastructure or provider details leak here.

Versioning rule:
  event_version=1 is the initial version. A breaking schema change
  produces event_version=2. Consumers declare which version they can
  handle; both coexist through a deprecation window.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any


@dataclass(frozen=True)
class IntegrationEvent:
    """
    Cross-context, published-language event. The backbone's unit of exchange.

    Fields match the standard envelope (event-storming.md §7):
      event_id       — globally unique; idempotency key for consumers.
      event_name     — canonical past-tense name in Ubiquitous Language.
      event_version  — schema version (start at 1; bump on breaking change).
      occurred_at    — business time (UTC) when the fact happened.
      actor_id       — the role-in-scope (or EOS principal) that caused it.
      correlation_id — links all events in one business process/saga.
      causation_id   — the event_id (or command_id) that directly caused this.
      scope_id       — the Community/Club/Venue/Platform scope (multi-tenancy).
      aggregate_id   — identity of the aggregate that emitted this event.
      aggregate_type — name of the aggregate class (e.g., "Community").
      payload        — domain-meaningful facts; no infrastructure leakage.
    """

    event_name: str
    aggregate_id: str
    aggregate_type: str
    payload: dict[str, Any]

    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_version: int = 1
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    actor_id: str | None = None
    correlation_id: str | None = None
    causation_id: str | None = None
    scope_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Full serialized form for logging, broker dispatch, and EOS observation."""
        return {
            "event_id": self.event_id,
            "event_name": self.event_name,
            "event_version": self.event_version,
            "occurred_at": self.occurred_at.isoformat(),
            "actor_id": self.actor_id,
            "correlation_id": self.correlation_id,
            "causation_id": self.causation_id,
            "scope_id": self.scope_id,
            "aggregate_id": self.aggregate_id,
            "aggregate_type": self.aggregate_type,
            "payload": self.payload,
        }

    @classmethod
    def from_domain_event(
        cls,
        domain_event: Any,
        aggregate_type: str,
        aggregate_id: str,
        payload: dict[str, Any],
    ) -> "IntegrationEvent":
        """
        Construct an IntegrationEvent from a DomainEvent.
        Called by the infrastructure event dispatcher after persistence.
        """
        return cls(
            event_name=domain_event.event_name,
            aggregate_id=aggregate_id,
            aggregate_type=aggregate_type,
            payload=payload,
            event_id=domain_event.event_id,
            event_version=domain_event.event_version,
            occurred_at=domain_event.occurred_at,
            actor_id=domain_event.actor_id,
            correlation_id=domain_event.correlation_id,
            causation_id=domain_event.causation_id,
            scope_id=domain_event.scope_id,
        )
