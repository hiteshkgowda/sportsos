# ADR-0007 — Sagas for cross-context workflows; no distributed transactions

**Status:** Accepted
**Date:** 2026-06-29
**Deciders:** Architecture
**Context source:** `architecture.md` §5, §12.2; `event-storming.md` §5

## Context

Several SportsOS workflows span multiple bounded contexts and multiple aggregates and cannot complete in a single consistent step — most importantly Registration + Payment, Tournament Creation & Scheduling, Venue Booking + Payment, Refund Processing, Membership/Official Approval, and Settlement/Payout. Each aggregate keeps its own transactional invariant (e.g., capacity, no double-booking, money meaning), but the workflow that links them crosses boundaries. A two-phase commit across these contexts would couple their availability and scale poorly — precisely where the platform is most critical (money).

## Decision

Coordinate every multi-context workflow with a **saga (process manager)**: it listens for events, issues the next command, and defines an **explicit compensation** for each step's failure. **No distributed transactions / 2PC.** Each saga is (1) **idempotent on a correlation identity**, (2) explicit about **compensation** per step, (3) holder of **no business invariant** (those stay in aggregates), and (4) **observable** (its progress and failures are themselves events EOS can watch). Compensation favours **releasing holds and restoring availability** so the system never strands capacity, slots, or money (e.g., a failed payment releases the registration slot and promotes the waitlist).

## Rationale

- The business is **naturally eventual** (payment succeeds → registration confirms); sagas model this honestly.
- Avoids 2PC's **temporal coupling and fragility** while still guaranteeing correctness via per-aggregate invariants plus safe compensation.
- Keeps coordination as a **separable layer** (invariants in aggregates, coordination in sagas, intelligence in EOS), so workflows evolve without touching domain rules.

## Consequences

- **Positive:** Resilient cross-context workflows; bounded failure blast-radius; no stranded money/slots; sagas composable and observable; new workflows are new sagas over the existing stream.
- **Negative / watch:** Eventual consistency between aggregates is visible (e.g., a registration is briefly Pending) — UX and read models must account for in-flight states; compensation logic must be designed and tested for every step.

## Alternatives considered

- **Two-phase commit / distributed transactions** — rejected: couples availability, scales poorly, fragile at the money path (§12.2).
- **Ad-hoc cross-context orchestration in application code** — rejected: scatters coordination, hides compensation, and erodes module boundaries (ADR-0001).
