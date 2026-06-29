"""
Base domain building blocks — concrete implementations.

These classes form the shared kernel that every bounded context builds on.
They carry no business logic — only structural contracts.

Design decisions:
  - EntityId wraps UUID to give IDs a domain type (prevents passing a
    CommunityId where a UserId is expected once we add domain-specific
    ID subclasses).
  - AggregateRoot collects domain events as an internal list; the
    infrastructure layer drains and dispatches them AFTER the aggregate
    state is persisted (publish-after-commit pattern).
  - ValueObject uses __eq__ / __hash__ by value; it is frozen (immutable)
    via dataclass(frozen=True).
  - DomainEvent carries the minimal envelope fields from event-storming.md §7;
    each bounded context's event sub-classes add domain-specific fields.
"""

from __future__ import annotations

import uuid
from abc import ABC
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any


# ---------------------------------------------------------------------------
# EntityId
# ---------------------------------------------------------------------------


class EntityId:
    """Strongly-typed UUID wrapper. Subclass to create context-specific IDs."""

    __slots__ = ("_value",)

    def __init__(self, value: uuid.UUID | str | None = None) -> None:
        if value is None:
            self._value = uuid.uuid4()
        elif isinstance(value, str):
            self._value = uuid.UUID(value)
        elif isinstance(value, uuid.UUID):
            self._value = value
        else:
            raise TypeError(f"EntityId requires UUID or str, got {type(value)}")

    @property
    def value(self) -> uuid.UUID:
        return self._value

    def __str__(self) -> str:
        return str(self._value)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self._value!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, EntityId):
            return NotImplemented
        return self._value == other._value

    def __hash__(self) -> int:
        return hash(self._value)


# ---------------------------------------------------------------------------
# Entity
# ---------------------------------------------------------------------------


class Entity:
    """
    Has a stable identity (EntityId). Two entities are equal if and only if
    they have the same identity — regardless of their attribute values.
    """

    def __init__(self, id: EntityId) -> None:
        self._id = id

    @property
    def id(self) -> EntityId:
        return self._id

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Entity):
            return NotImplemented
        return self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self._id})"


# ---------------------------------------------------------------------------
# AggregateRoot
# ---------------------------------------------------------------------------


class AggregateRoot(Entity):
    """
    An Entity that is the consistency boundary for a cluster of objects.
    Commands are handled through the aggregate root; it enforces invariants
    and collects domain events that are dispatched after persistence.

    Usage:
        class Community(AggregateRoot):
            def create(self, name: str, ...) -> None:
                # validate invariants ...
                self._record(CommunityCreated(community_id=self.id, ...))

    The infrastructure layer calls aggregate.collect_events() after
    successfully persisting the aggregate's state, then dispatches
    the collected events onto the EventBus.
    """

    def __init__(self, id: EntityId) -> None:
        super().__init__(id)
        self._domain_events: list[DomainEvent] = []
        self._version: int = 0

    def _record(self, event: DomainEvent) -> None:
        """Append a domain event to the pending list."""
        self._domain_events.append(event)

    def collect_events(self) -> list[DomainEvent]:
        """Drain and return all pending domain events. Called by infrastructure."""
        events = list(self._domain_events)
        self._domain_events.clear()
        return events

    @property
    def version(self) -> int:
        """Optimistic-concurrency version counter."""
        return self._version

    def _increment_version(self) -> None:
        self._version += 1


# ---------------------------------------------------------------------------
# ValueObject
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ValueObject:
    """
    Immutable concept defined by its attributes. Two value objects with
    the same attributes are equal.

    Subclass using @dataclass(frozen=True):
        @dataclass(frozen=True)
        class Money(ValueObject):
            amount: Decimal
            currency: str

    Do NOT inherit __init__ from ValueObject — dataclass generates it.
    """

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        """Override to add validation. Raise ValueError on invalid state."""


# ---------------------------------------------------------------------------
# DomainEvent
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DomainEvent:
    """
    A business fact that occurred within an aggregate. Immutable once created.

    Carries the standard envelope from event-storming.md §7:
      event_id       — globally unique identifier (idempotency key).
      event_name     — canonical past-tense name in Ubiquitous Language.
      event_version  — schema version for backward-compatible evolution.
      occurred_at    — when the fact happened (business time, UTC).
      actor_id       — the role-in-scope that caused the event.
      correlation_id — ties all events in one business process/saga.
      causation_id   — the ID of the command/event that caused this one.
      scope_id       — the Community/Club/Venue/Platform scope.

    Subclass to add domain-specific payload:
        @dataclass(frozen=True)
        class CommunityCreated(DomainEvent):
            community_id: str
            name: str
            visibility: str
    """

    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_name: str = field(init=False, default="")
    event_version: int = field(default=1)
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    actor_id: str | None = field(default=None)
    correlation_id: str | None = field(default=None)
    causation_id: str | None = field(default=None)
    scope_id: str | None = field(default=None)

    def __init_subclass__(cls, event_name: str = "", **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if event_name:
            cls.__dataclass_fields__["event_name"].default = event_name  # type: ignore[attr-defined]

    def to_dict(self) -> dict[str, Any]:
        """Serialize for logging and event backbone dispatch."""
        return {
            "event_id": self.event_id,
            "event_name": self.event_name,
            "event_version": self.event_version,
            "occurred_at": self.occurred_at.isoformat(),
            "actor_id": self.actor_id,
            "correlation_id": self.correlation_id,
            "causation_id": self.causation_id,
            "scope_id": self.scope_id,
        }


# ---------------------------------------------------------------------------
# DomainException
# ---------------------------------------------------------------------------


class DomainException(Exception):
    """
    Base class for all domain-layer exceptions.

    Domain exceptions are business-rule violations, not system errors.
    They bubble up through the application layer and are translated to
    appropriate HTTP responses (usually 4xx) by the interfaces layer.

    Subclass per context:
        class CapacityExceeded(DomainException):
            ...
    """

    def __init__(self, message: str, code: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.code = code or self.__class__.__name__

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r}, code={self.code!r})"
