# ADR-0003 — Multi-tenant by default with scope as a first-class concept

**Status:** Accepted
**Date:** 2026-06-29
**Deciders:** Architecture
**Context source:** `architecture.md` §1.5, §8; `capability-map.md` §7

## Context

SportsOS is one platform serving thousands of independent communities, clubs, and venues. Tenancy retrofitted onto a single-tenant design is a notorious, high-risk rewrite. Authorization, data access, and the event stream all need to respect tenant boundaries from the very first commit.

## Decision

Make the platform **multi-tenant by default**, with **Scope** (Community / Club / Venue / Platform) as a **first-class concept** woven through identity, authorization, data, and the event envelope. A User is global (one human, one identity) but participates **within scopes**; every aggregate, event, and read model is **tagged with its owning scope**. Authorization is the **(Capability × Scope × Role)** triad; grants never leak across scopes. Scope is **propagated end to end** — established at authentication, carried on every command, stamped on every event, and inherited by sagas and by EOS (which can see nothing beyond the requesting actor's scope).

## Rationale

- Building scope into the model from day one makes isolation **reliable rather than incidental** and defense-in-depth (enforced at authz, data-access, and event layers).
- Enterprise tenancy (federations, white-label, data residency, dedicated isolation) becomes an **extension, not a rewrite**: add a higher-level scope (e.g., "Organization") and vary isolation strength per tenant tier behind the same abstraction.

## Consequences

- **Positive:** Strong isolation guarantees; no tenancy rewrite later; enterprise/residency support is configuration; consistent authorization model.
- **Negative / watch:** Every query and authorization decision **must** be scope-filtered — scope filtering is mandatory, and a missing filter is a security bug. Requires lint/review discipline and tests asserting cross-scope isolation.

## Alternatives considered

- **Single-tenant now, multi-tenant later** — rejected: the classic costly rewrite.
- **Separate deployment per tenant** — rejected for the default tier: operationally infeasible at thousands of communities; reserved only as an optional enterprise isolation strength.
