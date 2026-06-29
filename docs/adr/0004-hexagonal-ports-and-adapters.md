# ADR-0004 — Hexagonal/Clean internals with ports for all external systems

**Status:** Accepted
**Date:** 2026-06-29
**Deciders:** Architecture
**Context source:** `architecture.md` §2.4, §3, §9

## Context

SportsOS depends on several external systems that are generic, strategically replaceable, or high-stakes: payment processors, email/SMS/push providers, object storage, maps/geocoding, LLM providers, vector/semantic search, full-text search, identity providers, and realtime transport. The domain's value (correct sporting operations) must not be coupled to any vendor's model, and some generic domains (Payments) must be wrapped behind clean seams.

## Decision

Structure every module with **Hexagonal/Clean Architecture**: a **domain core** (entities, value objects, invariants, domain services) with **no outward dependencies**, surrounded by **ports** (interfaces the core defines for what it needs) and **adapters** (implementations for persistence, external systems, and transport). **Dependencies point inward.** Every external system is accessed **only through a port**, with an **anti-corruption layer** where the vendor model would otherwise leak (notably Payments and Identity).

## Rationale

- Operationalizes **Domain-First** and **Replaceable-Infrastructure**: the core knows nothing of a database, a payment vendor, or HTTP.
- A provider swap (new payment processor, different LLM, alternative search engine) touches **one adapter**, not the domain.
- Makes the domain **unit-testable in isolation** (ports stubbed), and keeps high-stakes generic domains cleanly isolated.

## Consequences

- **Positive:** Swappable vendors and transports; testable core; clean generic-domain wrapping; the broker swap (ADR-0002) and provider regionalization (§10) are adapter changes.
- **Negative / watch:** Some indirection/boilerplate (ports + adapters) that can feel heavy for trivial cases — justified for external/replaceable dependencies, not mandated for purely internal trivialities.

## Alternatives considered

- **Direct vendor SDK calls from domain/services** — rejected: couples the domain to vendors, leaks foreign models, blocks swaps, and pollutes tests.
- **A single shared "infrastructure" layer without per-module ports** — rejected: erodes module boundaries (ADR-0001) and centralizes coupling.
