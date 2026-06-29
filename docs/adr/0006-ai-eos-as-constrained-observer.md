# ADR-0006 — AI/EOS as a constrained observer-principal, never an owner

**Status:** Accepted
**Date:** 2026-06-29
**Deciders:** Architecture
**Context source:** `architecture.md` §1.2, §7, §12.3; `capability-map.md` §6; `domain-model.md` §7

## Context

SportsOS is AI-native: the long-term EOS vision is a system that understands the full operational state and progressively automates coordination. But AI is probabilistic, while the core operations it would touch (money, schedules, access) are unforgiving. Coupling intelligence into business logic would make the most volatile component authoritative over the least-forgiving guarantees and a single point of failure.

## Decision

Place the **Sports Intelligence (EOS)** module as a **constrained observer-principal**, downstream of everything and depended-upon by nothing in the core:

- It **observes** the event backbone and the read models it is entitled to see (scope/RBAC-bounded).
- It **owns only its own derived state** (insights, recommendations, embeddings, an action log) — **no business aggregate, no core invariant**.
- It **acts only by issuing commands through the owning aggregates**, which validate them exactly as if a human issued them. It **cannot bypass any invariant or RBAC rule** and **cannot cross privacy/scope boundaries**.
- It advances the **autonomy ladder** — **Answer → Draft (human approves) → Supervised Action** — **opt-in per capability and per scope**, one rung at a time as trust is earned.
- Every action is **audited** (`AIActionDrafted/Approved/Executed`), supervised actions are **overridable**, and **EOS is removable** — disable it and every flow still runs by human action.

## Rationale

- Keeps the volatile AI layer **modular, replaceable, and safe** while still pursuing the AI-native vision.
- Humans stay in control via RBAC, approval rungs, audit, and removability.
- Increasing autonomy becomes a **trust/policy** change, never a loosening of domain rules.

## Consequences

- **Positive:** AI value without AI risk to core correctness; provider-swappable (behind the LLM port, ADR-0004); trust earned incrementally; full auditability.
- **Negative / watch:** EOS cannot "just do it" — it works within the same contracts and latency as humans; supervised autonomy requires explicit per-scope policy and feature-flagged rollout.

## Alternatives considered

- **AI-controlled workflows / AI owning aggregates** — rejected: makes the probabilistic component authoritative over money/schedules; unacceptable (§12.3).
- **Embedding AI calls inside business logic** — rejected: couples the core to a volatile, replaceable dependency and breaks the "removable" guarantee.
