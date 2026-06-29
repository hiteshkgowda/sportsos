"""
Shared kernel — the stable foundation imported by all layers.

Contains the base building blocks of the domain (Entity, AggregateRoot,
ValueObject, DomainEvent) and the platform-level infrastructure
(EventEnvelope, EventBus) that all bounded contexts use.

Sub-packages:
  domain/     — Base domain classes: Entity, AggregateRoot, ValueObject,
                DomainEvent. The skeleton every context builds on.
  events/     — EventEnvelope (the standard event contract from
                event-storming.md §7), EventBus protocol, EventRegistry.
  exceptions/ — Base exception hierarchy used platform-wide.
  security/   — RBAC primitives: Scope, Permission, the (Capability ×
                Scope × Role) authorization check interface.
  types/      — Common platform types: EntityId, ActorRef, ScopeRef,
                CorrelationId, CausationId.
  config/     — Application settings (Pydantic BaseSettings).
  logging/    — Structured logging setup with correlation context.

Rules:
  - shared/ has NO dependencies on domain/, application/, infrastructure/,
    or interfaces/. It is the kernel — everyone imports from it; it
    imports from nothing in the project.
  - Keep it small. Only things EVERY context genuinely needs belong here.
"""
