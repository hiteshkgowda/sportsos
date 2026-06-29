"""
Base domain building blocks.

These are the skeletons every bounded context inherits from. They carry
no business logic — only the structural contracts (identity, lifecycle,
event collection) that the domain model requires.

Classes defined here (full implementations in base.py):
  EntityId        — Strongly-typed UUID wrapper for aggregate/entity IDs.
  Entity          — Has identity (EntityId); equality is by identity.
  AggregateRoot   — An Entity that is the consistency boundary. Collects
                    DomainEvents during command handling; they are
                    dispatched by the infrastructure after persistence.
  ValueObject     — Immutable; equality is by value, not identity.
  DomainEvent     — A business fact that occurred within an aggregate.
                    Carries the event-storming.md §7 envelope fields.
  DomainException — Base class for domain-layer exceptions.
"""

from app.shared.domain.base import (
    AggregateRoot,
    DomainEvent,
    DomainException,
    Entity,
    EntityId,
    ValueObject,
)

__all__ = [
    "EntityId",
    "Entity",
    "AggregateRoot",
    "ValueObject",
    "DomainEvent",
    "DomainException",
]
