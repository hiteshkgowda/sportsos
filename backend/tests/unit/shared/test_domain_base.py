"""
Unit tests for the shared domain building blocks.

Tests: EntityId, Entity, AggregateRoot, ValueObject, DomainEvent.
No I/O. No database. No network.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass

import pytest

from app.shared.domain.base import (
    AggregateRoot,
    DomainEvent,
    DomainException,
    Entity,
    EntityId,
    ValueObject,
)


# ---------------------------------------------------------------------------
# EntityId
# ---------------------------------------------------------------------------


class TestEntityId:
    def test_generates_uuid_when_none(self) -> None:
        eid = EntityId()
        assert isinstance(eid.value, uuid.UUID)

    def test_accepts_uuid_object(self) -> None:
        raw = uuid.uuid4()
        eid = EntityId(raw)
        assert eid.value == raw

    def test_accepts_uuid_string(self) -> None:
        raw = uuid.uuid4()
        eid = EntityId(str(raw))
        assert eid.value == raw

    def test_rejects_invalid_string(self) -> None:
        with pytest.raises(ValueError):
            EntityId("not-a-uuid")

    def test_rejects_invalid_type(self) -> None:
        with pytest.raises(TypeError):
            EntityId(12345)  # type: ignore[arg-type]

    def test_equality_by_value(self) -> None:
        raw = uuid.uuid4()
        assert EntityId(raw) == EntityId(raw)

    def test_inequality_different_uuid(self) -> None:
        assert EntityId() != EntityId()

    def test_hashable(self) -> None:
        eid = EntityId()
        s: set[EntityId] = {eid, eid}
        assert len(s) == 1

    def test_str_is_uuid_string(self) -> None:
        raw = uuid.uuid4()
        assert str(EntityId(raw)) == str(raw)

    def test_repr_includes_class_name(self) -> None:
        eid = EntityId()
        assert "EntityId" in repr(eid)


# ---------------------------------------------------------------------------
# Entity
# ---------------------------------------------------------------------------


class TestEntity:
    def test_equality_by_id(self) -> None:
        eid = EntityId()
        e1 = Entity(eid)
        e2 = Entity(eid)
        assert e1 == e2

    def test_inequality_different_id(self) -> None:
        assert Entity(EntityId()) != Entity(EntityId())

    def test_hash_by_id(self) -> None:
        eid = EntityId()
        e = Entity(eid)
        d = {e: "value"}
        assert d[Entity(eid)] == "value"

    def test_id_property(self) -> None:
        eid = EntityId()
        assert Entity(eid).id is eid

    def test_repr(self) -> None:
        e = Entity(EntityId())
        assert "Entity" in repr(e)


# ---------------------------------------------------------------------------
# AggregateRoot
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SomethingHappened(DomainEvent):
    pass


class TestAggregateRoot:
    def test_starts_with_no_events(self) -> None:
        root = AggregateRoot(EntityId())
        assert root.collect_events() == []

    def test_record_adds_event(self) -> None:
        root = AggregateRoot(EntityId())
        event = SomethingHappened(actor_id="user-1")
        root._record(event)
        assert len(root.collect_events()) == 1

    def test_collect_drains_events(self) -> None:
        root = AggregateRoot(EntityId())
        root._record(SomethingHappened())
        events = root.collect_events()
        assert len(events) == 1
        assert root.collect_events() == []  # drained

    def test_version_starts_at_zero(self) -> None:
        root = AggregateRoot(EntityId())
        assert root.version == 0

    def test_increment_version(self) -> None:
        root = AggregateRoot(EntityId())
        root._increment_version()
        assert root.version == 1

    def test_multiple_events_preserved_in_order(self) -> None:
        root = AggregateRoot(EntityId())
        e1 = SomethingHappened(actor_id="a")
        e2 = SomethingHappened(actor_id="b")
        root._record(e1)
        root._record(e2)
        events = root.collect_events()
        assert events[0].actor_id == "a"
        assert events[1].actor_id == "b"


# ---------------------------------------------------------------------------
# ValueObject
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Money(ValueObject):
    amount: int
    currency: str

    def _validate(self) -> None:
        if self.amount < 0:
            raise ValueError("amount must be non-negative")
        if len(self.currency) != 3:
            raise ValueError("currency must be a 3-char ISO code")


class TestValueObject:
    def test_equality_by_value(self) -> None:
        assert Money(100, "USD") == Money(100, "USD")

    def test_inequality_different_value(self) -> None:
        assert Money(100, "USD") != Money(200, "USD")

    def test_immutable(self) -> None:
        m = Money(100, "USD")
        with pytest.raises((AttributeError, TypeError)):
            m.amount = 200  # type: ignore[misc]

    def test_validation_runs_on_creation(self) -> None:
        with pytest.raises(ValueError, match="non-negative"):
            Money(-1, "USD")

    def test_invalid_currency_code(self) -> None:
        with pytest.raises(ValueError, match="3-char"):
            Money(100, "INVALID")

    def test_hashable(self) -> None:
        m = Money(100, "USD")
        s: set[Money] = {m, Money(100, "USD")}
        assert len(s) == 1


# ---------------------------------------------------------------------------
# DomainEvent
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class OrderPlaced(DomainEvent):
    order_id: str = ""


class TestDomainEvent:
    def test_has_unique_event_id(self) -> None:
        e1 = OrderPlaced(order_id="o1")
        e2 = OrderPlaced(order_id="o2")
        assert e1.event_id != e2.event_id

    def test_occurred_at_is_set(self) -> None:
        e = OrderPlaced()
        assert e.occurred_at is not None

    def test_to_dict_contains_envelope_fields(self) -> None:
        e = OrderPlaced(actor_id="user-1", correlation_id="corr-1")
        d = e.to_dict()
        assert "event_id" in d
        assert "occurred_at" in d
        assert d["actor_id"] == "user-1"
        assert d["correlation_id"] == "corr-1"

    def test_immutable(self) -> None:
        e = OrderPlaced()
        with pytest.raises((AttributeError, TypeError)):
            e.actor_id = "other"  # type: ignore[misc]

    def test_event_version_default(self) -> None:
        assert OrderPlaced().event_version == 1


# ---------------------------------------------------------------------------
# DomainException
# ---------------------------------------------------------------------------


class TestDomainException:
    def test_code_defaults_to_class_name(self) -> None:
        exc = DomainException("oops")
        assert exc.code == "DomainException"

    def test_custom_code(self) -> None:
        exc = DomainException("oops", code="CUSTOM_CODE")
        assert exc.code == "CUSTOM_CODE"

    def test_message_attribute(self) -> None:
        exc = DomainException("something went wrong")
        assert exc.message == "something went wrong"

    def test_is_exception(self) -> None:
        with pytest.raises(DomainException):
            raise DomainException("boom")
