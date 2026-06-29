"""
EventBus protocol and related types.

EventBus is a Protocol (structural typing) so any implementation that
satisfies the interface can be used without inheriting from a base class.
This lets the infrastructure/ provide an in-process implementation today
and a broker-backed one later — callers bind to the Protocol, not a class.
"""

from __future__ import annotations

from typing import Awaitable, Callable, Protocol, TypeAlias

from app.shared.domain.base import DomainEvent

# A handler is any async callable that takes a DomainEvent.
EventHandler: TypeAlias = Callable[[DomainEvent], Awaitable[None]]


class EventSubscription:
    """Represents an active subscription. Used to unsubscribe if needed."""

    __slots__ = ("event_type", "handler")

    def __init__(self, event_type: type[DomainEvent], handler: EventHandler) -> None:
        self.event_type = event_type
        self.handler = handler


class EventBus(Protocol):
    """
    The event backbone interface.

    Publish: after an aggregate's state is persisted, the infrastructure
    calls publish() for each collected domain event.

    Subscribe: application-layer handlers and cross-context reaction
    handlers register via subscribe().

    Ordering guarantee: per-aggregate events are published in collection
    order (the order they were recorded inside the aggregate).
    Global ordering is NOT guaranteed — design consumers accordingly.

    Idempotency: consumers MUST be idempotent on event_id, because
    at-least-once delivery means duplicates are possible once the
    transport is broker-backed.
    """

    async def publish(self, event: DomainEvent) -> None:
        """Publish a single domain event to all registered handlers."""
        ...

    async def publish_all(self, events: list[DomainEvent]) -> None:
        """Publish a list of domain events in order."""
        ...

    def subscribe(
        self,
        event_type: type[DomainEvent],
        handler: EventHandler,
    ) -> EventSubscription:
        """Register a handler for a specific event type. Returns a subscription."""
        ...

    def unsubscribe(self, subscription: EventSubscription) -> None:
        """Remove a previously registered handler."""
        ...
