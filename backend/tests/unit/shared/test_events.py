"""
Unit tests for InProcessEventBus and the event envelope.
"""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from app.infrastructure.events.in_process_bus import InProcessEventBus
from app.shared.domain.base import DomainEvent
from app.shared.events.bus import EventSubscription
from app.shared.events.envelope import IntegrationEvent
from app.shared.exceptions.base import EventDeliveryError


@dataclass(frozen=True)
class OrderCreated(DomainEvent):
    order_id: str = ""


@dataclass(frozen=True)
class OrderCancelled(DomainEvent):
    order_id: str = ""


class TestInProcessEventBus:
    @pytest.fixture
    def bus(self) -> InProcessEventBus:
        return InProcessEventBus()

    async def test_publish_calls_subscribed_handler(self, bus: InProcessEventBus) -> None:
        received: list[DomainEvent] = []

        async def handler(event: DomainEvent) -> None:
            received.append(event)

        bus.subscribe(OrderCreated, handler)
        event = OrderCreated(order_id="o-1")
        await bus.publish(event)

        assert len(received) == 1
        assert received[0] is event

    async def test_publish_no_handlers_is_silent(self, bus: InProcessEventBus) -> None:
        # Should not raise even with no handlers registered.
        await bus.publish(OrderCreated(order_id="o-1"))

    async def test_publish_all_calls_handlers_in_order(
        self, bus: InProcessEventBus
    ) -> None:
        order: list[str] = []

        async def handler(event: DomainEvent) -> None:
            if isinstance(event, OrderCreated):
                order.append(f"created:{event.order_id}")
            elif isinstance(event, OrderCancelled):
                order.append(f"cancelled:{event.order_id}")

        bus.subscribe(OrderCreated, handler)
        bus.subscribe(OrderCancelled, handler)

        await bus.publish_all([
            OrderCreated(order_id="o-1"),
            OrderCancelled(order_id="o-1"),
        ])

        assert order == ["created:o-1", "cancelled:o-1"]

    async def test_unsubscribe_stops_delivery(self, bus: InProcessEventBus) -> None:
        received: list[DomainEvent] = []

        async def handler(event: DomainEvent) -> None:
            received.append(event)

        sub = bus.subscribe(OrderCreated, handler)
        bus.unsubscribe(sub)
        await bus.publish(OrderCreated())

        assert received == []

    async def test_unsubscribe_twice_is_idempotent(
        self, bus: InProcessEventBus
    ) -> None:
        async def handler(event: DomainEvent) -> None:
            pass

        sub = bus.subscribe(OrderCreated, handler)
        bus.unsubscribe(sub)
        bus.unsubscribe(sub)  # should not raise

    async def test_handler_exception_raises_event_delivery_error(
        self, bus: InProcessEventBus
    ) -> None:
        async def bad_handler(event: DomainEvent) -> None:
            raise RuntimeError("boom")

        bus.subscribe(OrderCreated, bad_handler)

        with pytest.raises(EventDeliveryError):
            await bus.publish(OrderCreated())

    def test_handler_count(self, bus: InProcessEventBus) -> None:
        async def h1(e: DomainEvent) -> None:
            pass

        async def h2(e: DomainEvent) -> None:
            pass

        bus.subscribe(OrderCreated, h1)
        bus.subscribe(OrderCreated, h2)
        assert bus.handler_count == 2

    async def test_supertype_subscription_catches_subtype(
        self, bus: InProcessEventBus
    ) -> None:
        """Handler subscribed to DomainEvent receives all event types."""
        received: list[DomainEvent] = []

        async def catch_all(event: DomainEvent) -> None:
            received.append(event)

        bus.subscribe(DomainEvent, catch_all)
        await bus.publish(OrderCreated(order_id="o-1"))
        await bus.publish(OrderCancelled(order_id="o-1"))

        assert len(received) == 2

    def test_subscription_returns_correct_type(
        self, bus: InProcessEventBus
    ) -> None:
        async def handler(event: DomainEvent) -> None:
            pass

        sub = bus.subscribe(OrderCreated, handler)
        assert isinstance(sub, EventSubscription)
        assert sub.event_type is OrderCreated


class TestIntegrationEvent:
    def test_to_dict_contains_all_envelope_fields(self) -> None:
        event = IntegrationEvent(
            event_name="CommunityCreated",
            aggregate_id="agg-1",
            aggregate_type="Community",
            payload={"name": "Sunday Badminton"},
            actor_id="user-1",
            correlation_id="corr-1",
            scope_id="scope-1",
        )
        d = event.to_dict()
        assert d["event_name"] == "CommunityCreated"
        assert d["aggregate_type"] == "Community"
        assert d["payload"] == {"name": "Sunday Badminton"}
        assert d["actor_id"] == "user-1"
        assert d["correlation_id"] == "corr-1"
        assert d["scope_id"] == "scope-1"

    def test_from_domain_event_copies_envelope(self) -> None:
        domain_event = OrderCreated(
            order_id="o-1",
            actor_id="u-1",
            correlation_id="c-1",
            scope_id="s-1",
        )
        integration_event = IntegrationEvent.from_domain_event(
            domain_event=domain_event,
            aggregate_type="Order",
            aggregate_id="o-1",
            payload={"order_id": "o-1"},
        )
        assert integration_event.actor_id == "u-1"
        assert integration_event.correlation_id == "c-1"
        assert integration_event.scope_id == "s-1"
        assert integration_event.event_id == domain_event.event_id

    def test_immutable(self) -> None:
        event = IntegrationEvent(
            event_name="X",
            aggregate_id="1",
            aggregate_type="T",
            payload={},
        )
        with pytest.raises((AttributeError, TypeError)):
            event.event_name = "Y"  # type: ignore[misc]
