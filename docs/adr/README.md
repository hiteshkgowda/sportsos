# Architecture Decision Records

This directory records the significant architectural decisions of SportsOS. Each ADR captures the **context**, the **decision**, and the **rationale & consequences** of one choice. ADRs are **immutable once accepted** — a later decision *supersedes* an earlier one (it never edits it), preserving the full decision history.

Format: lightweight [Michael Nygard ADR](https://github.com/joelparkerhenderson/architecture-decision-record) style.

## Index

| ADR | Title | Status |
|---|---|---|
| [ADR-0001](0001-modular-monolith-first.md) | Modular Monolith first, service-ready later | Accepted |
| [ADR-0002](0002-event-driven-backbone.md) | Event-driven backbone from day one (in-process, broker-ready) | Accepted |
| [ADR-0003](0003-multi-tenant-by-default.md) | Multi-tenant by default with scope as a first-class concept | Accepted |
| [ADR-0004](0004-hexagonal-ports-and-adapters.md) | Hexagonal/Clean internals with ports for all external systems | Accepted |
| [ADR-0005](0005-cqrs-readiness-not-cqrs-everywhere.md) | CQRS-readiness, not CQRS-everywhere (and no event sourcing as primary store) | Accepted |
| [ADR-0006](0006-ai-eos-as-constrained-observer.md) | AI/EOS as a constrained observer-principal, never an owner | Accepted |
| [ADR-0007](0007-sagas-not-distributed-transactions.md) | Sagas for cross-context workflows; no distributed transactions | Accepted |

See [`../architecture.md`](../architecture.md) §11 for the summary table and the sections each ADR derives from.
