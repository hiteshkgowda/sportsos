# ADR-0005 — CQRS-readiness, not CQRS-everywhere (and no event sourcing as primary store)

**Status:** Accepted
**Date:** 2026-06-29
**Deciders:** Architecture
**Context source:** `architecture.md` §2.5, §10, §12.4

## Context

SportsOS has both write-correctness-critical surfaces (registration, payment, scheduling) and read-heavy, fan-out-shaped surfaces (discovery feeds, dashboards, standings, analytics, EOS retrieval). Full CQRS and event sourcing everywhere would add significant complexity (projection rebuilds, historical event schema evolution, snapshotting) that is unjustified before load demands it — but coupling all reads to the write model would not scale on the heavy surfaces.

## Decision

Adopt **CQRS-readiness, not CQRS-everywhere**: keep a clean **seam between command paths (through aggregates) and read paths (purpose-built read models projected from events)**, but do **not** mandate separate read models on day one. Many reads may be served directly from the write model in V1; heavy read surfaces adopt **dedicated read models when load justifies it**, with **no re-architecture** required. Separately, **do not adopt event sourcing as the primary persistence model**: default to **state-based persistence**, while the **event backbone** (ADR-0002) carries integration and the audit/observation stream. A specific aggregate may adopt event sourcing later **behind its port** if its needs warrant — a local choice, not a platform mandate.

## Rationale

- Applies CQRS **surgically where it pays off** instead of taxing every surface.
- Gets the benefits of events (integration, audit, EOS feed) **without** event sourcing's costs everywhere.
- Embodies "build the seam now, defer the scaled implementation" (no premature optimization, §12.5).

## Consequences

- **Positive:** Simple where simple suffices; scalable where it must be; read models can be introduced/cached/replayed from the backbone without disturbing the write model.
- **Negative / watch:** Read models, once introduced, are eventually consistent with writes — surfaces using them must tolerate that (acceptable for feeds/dashboards/standings; not used for in-aggregate invariant checks).

## Alternatives considered

- **Full CQRS + event sourcing everywhere** — rejected: premature complexity, steep cost, slows the core (§12.4).
- **All reads from the write model forever** — rejected: heavy read/fan-out surfaces (discovery, analytics, EOS) would not scale.
