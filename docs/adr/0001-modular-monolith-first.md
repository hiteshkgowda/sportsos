# ADR-0001 — Modular Monolith first, service-ready later

**Status:** Accepted
**Date:** 2026-06-29
**Deciders:** Architecture
**Context source:** `architecture.md` §1.8, §2.1, §10, §12.1

## Context

SportsOS spans many bounded contexts (Identity, Community, Activity, Competition, Venue, Officiating, Payments, Communication, Notifications, Discovery, Reputation, Analytics, EOS, Administration). The team is small and pre-product-market-fit. We need strong boundaries to protect domain coherence, but we cannot afford the cost of a distributed system before we have the scale or organizational pressure that justifies it.

## Decision

Ship SportsOS as a **single deployable, internally modular monolith**: one module per bounded context, with **strict boundaries** enforced in code structure and dependency rules. Modules communicate only through **explicit in-process contracts** and the **event backbone** (ADR-0002) — never by sharing internal models or storage. Extract a module into its own service **only when a concrete pressure** (independent scale, team ownership) justifies it.

## Rationale

- Microservices' costs (distributed transactions, pervasive eventual consistency, network failure modes, operational overhead) are paid up front and are crippling for a small team with no scale need yet.
- A disciplined modular monolith delivers the real prize — bounded-context isolation and an event spine — at a fraction of the cost.
- Because boundaries and event contracts are **real from day one**, later extraction to a service is a **deployment change, not a rewrite**.

## Consequences

- **Positive:** Fast delivery; one thing to deploy/debug; model coherence protected; extraction available when earned (`architecture.md` §10 High-Growth stage).
- **Negative / watch:** Boundary discipline must be actively enforced (it is tempting to cross a boundary in-process). Module independence is a convention backed by structure, not by a network — requires vigilance and review.

## Alternatives considered

- **Microservices from day one** — rejected: cost without benefit pre-scale (§12.1).
- **Unstructured ("big ball of mud") monolith** — rejected: couples contexts, starves the EOS vision of an event stream, rots the domain.
