"""
In-process EventBus — the concrete implementation for Milestone 1.

Satisfies the EventBus Protocol defined in app/shared/events/bus.py.

Design:
- All handlers are called in subscription order.
- Handler exceptions are logged and re-raised (fail-fast during development).
  In a future broker-backed implementation, failed handlers will be retried
  via dead-letter queues.
- Events are dispatched to handlers for their exact type AND all parent types
  in the MRO, enabling "catch all DomainEvents" subscriptions.
- This implementation is not thread-safe for concurrent subscribe()/publish()
  calls from different tasks. Since we use asyncio (single-threaded event
  loop), this is safe. If Celery workers share the bus, wrap with a lock.

Broker upgrade path (ADR-0002):
  Replace this class with a BrokerEventBus that publishes to Redis Streams
  or Kafka. The container wires whichever implementation is active. All
  callers depend on the EventBus Protocol — no call-site changes needed.
"""

from __future__ import annotations

import structlog

from app.shared.domain.base import DomainEvent
from app.shared.events.bus import EventHandler, EventSubscription
from app.shared.exceptions.base import EventDeliveryError

log = structlog.get_logger(__name__)


class InProcessEventBus:
    """
    Synchronous-in-async in-process event dispatcher.

    Implements the EventBus Protocol. Handlers are called in the same
    asyncio task as the publisher (no background tasks, no scheduling).
    This provides strong consistency: if a handler fails, the publish()
    call fails, letting the repository/use-case decide how to handle it.
    """

    def __init__(self) -> None:
        # event_type → ordered list of handlers
        self._handlers: dict[type[DomainEvent], list[EventHandler]] = {}

    async def publish(self, event: DomainEvent) -> None:
        """
        Dispatch an event to all handlers whose subscribed type is
        equal to or a supertype of the event's type.
        """
        handlers = self._collect_handlers(type(event))
        if not handlers:
            log.debug("event_no_handlers", event_name=event.event_name)
            return

        log.debug(
            "event_dispatching",
            event_name=event.event_name,
            event_id=event.event_id,
            handler_count=len(handlers),
        )

        for handler in handlers:
            try:
                await handler(event)
            except Exception as exc:
                log.exception(
                    "event_handler_failed",
                    event_name=event.event_name,
                    event_id=event.event_id,
                    handler=f"{handler.__module__}.{handler.__qualname__}",
                    exc_info=exc,
                )
                raise EventDeliveryError(
                    message=(
                        f"Handler '{handler.__qualname__}' failed for "
                        f"event '{event.event_name}': {exc}"
                    ),
                    event_name=event.event_name,
                ) from exc

        log.debug(
            "event_dispatched",
            event_name=event.event_name,
            event_id=event.event_id,
        )

    async def publish_all(self, events: list[DomainEvent]) -> None:
        """Publish events in order. Stops on first handler failure."""
        for event in events:
            await self.publish(event)

    def subscribe(
        self,
        event_type: type[DomainEvent],
        handler: EventHandler,
    ) -> EventSubscription:
        """Register a handler for the given event type."""
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
        log.debug(
            "event_handler_registered",
            event_type=event_type.__name__,
            handler=f"{handler.__module__}.{handler.__qualname__}",
        )
        return EventSubscription(event_type=event_type, handler=handler)

    def unsubscribe(self, subscription: EventSubscription) -> None:
        """Remove a previously registered handler."""
        handlers = self._handlers.get(subscription.event_type, [])
        try:
            handlers.remove(subscription.handler)
        except ValueError:
            pass  # Already removed — idempotent.

    def _collect_handlers(self, event_type: type[DomainEvent]) -> list[EventHandler]:
        """
        Collect all handlers whose subscribed type appears anywhere in the
        MRO of the dispatched event type.
        """
        result: list[EventHandler] = []
        for registered_type, handlers in self._handlers.items():
            if issubclass(event_type, registered_type):
                result.extend(handlers)
        return result

    @property
    def handler_count(self) -> int:
        """Total number of registered handlers. Useful for diagnostics."""
        return sum(len(h) for h in self._handlers.values())


# Expose a type alias so the Protocol is referenced rather than the concrete class.
EventBusImpl = InProcessEventBus
