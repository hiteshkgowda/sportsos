# ADR-0002 — Event-driven backbone from day one (in-process, broker-ready)

**Status:** Accepted
**Date:** 2026-06-29
**Deciders:** Architecture
**Context source:** `architecture.md` §2.2, §6; `event-storming.md`

## Context

Community sport is a stream of reactive facts (a payment succeeds → a registration confirms → a waitlist shrinks → a notification fires). The bounded contexts are autonomous and must stay decoupled, and the EOS/AI layer must be able to **observe everything** without being coupled into the core. Point-to-point calls between contexts would couple producers to every consumer and collapse under fan-out.

## Decision

Adopt an **event-driven backbone** as the primary integration mechanism between contexts. Contexts publish **domain events** (within-context) and **integration events** (cross-context published language). The backbone exists **in-process from day one** (a dispatcher within the monolith) behind a port, so it can later be backed by a **durable broker** without changing module code. Every event carries the standard envelope (Event ID, Name+Version, Occurred-At, Actor, Correlation ID, Causation ID, Tenant/Scope, subject refs, domain payload). Delivery is **at-least-once**; consumers are **idempotent**; failures **retry with backoff** and ultimately **dead-letter** (observable, replayable). Versioning is **additive-by-default; breaking ⇒ new version**.

## Rationale

- An event spine is the only way autonomous contexts collaborate without becoming a tangle, and it is the **precondition for an observing EOS** and for adding capabilities by subscription.
- Building it **now**, even in-process, means the swap to a broker at the Cloud stage (`architecture.md` §10) is an **adapter change, not an integration rewrite**.
- A backbone lets any number of consumers (including future ones and EOS) subscribe without the producer knowing — structurally enabling extensibility.

## Consequences

- **Positive:** Decoupled contexts; resilient fan-out; ready EOS feed; broker swap is a seam change; new capabilities attach by subscription.
- **Negative / watch:** Eventual consistency must be reasoned about explicitly (handled by sagas, ADR-0007); idempotency and envelope discipline are mandatory, not optional; integration events are a public contract and must evolve conservatively.

## Alternatives considered

- **Point-to-point synchronous calls** — rejected: tight coupling, fan-out collapse, no EOS feed.
- **Event sourcing as primary store** — rejected here, see ADR-0005: we want event-_driven_ integration without event-_sourced_ persistence costs.
