# SportsOS — Architecture

**Status:** Draft v1.0
**Phase:** Milestone 0 — Architecture & Product Definition (capstone)
**Owner:** Architecture
**Last updated:** 2026-06-29

> This document defines the **shape of the SportsOS platform** — the principles, style, boundaries, communication patterns, and evolution path that the implementation must follow for years. It is the capstone of Milestone 0 and the bridge into build.
>
> It deliberately contains **no database tables, no REST endpoints, and no code**. It designs the _platform_, not the software. Where it says "module," it means a bounded unit of ownership, not a deployment artifact; where it says "event," it means a business fact on the backbone, not a serialized payload.
>
> Upstream sources it must stay faithful to: `prd.md`, `domain-model.md`, `capability-map.md`, `event-storming.md`. Decisions introduced here are recorded as ADRs (§11, files under `docs/adr/`).

---

## 1. Architecture Philosophy

The principles below are the constitution of the platform. Every later decision is justified by reference to one of them. Each is stated with **why it exists** — because a principle without a reason is just a preference.

### 1.1 Domain First

**Principle:** The business domain (Domain Model) is the source of truth; technology serves it, never the reverse. Module boundaries follow bounded contexts; code structure follows the Ubiquitous Language.

**Why:** SportsOS's value is the _correctness and coherence of the sporting operation_ (registrations, money, schedules). If technical convenience drives boundaries, invariants leak across them and the model rots. Anchoring on the domain keeps the hard, differentiating logic clean and lets infrastructure change underneath it. (See §2 Hexagonal/Clean.)

### 1.2 AI as Observer (never owner)

**Principle:** The EOS/AI layer observes the event stream and acts only by issuing commands through the same aggregates and RBAC as a human. It owns no core invariant. Switch it off and every flow still runs.

**Why:** The product vision is AI-native, but AI is probabilistic and the core operations (money, schedules) are not allowed to be. Coupling intelligence into business logic would make the most volatile component a single point of failure for the most critical guarantees. Keeping AI a constrained observer/actor makes it modular, replaceable, and safe to advance up the autonomy ladder. (Domain Model §7; Capability Map §6; §7 here.)

### 1.3 Event-Driven Core

**Principle:** Bounded contexts integrate through published domain/integration events on a backbone, not by reaching into each other's state. Choreography by default; orchestration (sagas) where a process must be coordinated.

**Why:** Community sport _is_ a stream of reactive facts (Event Storming §1). An event-driven core is the only way many autonomous contexts collaborate without becoming a tangle — and it is the precondition for an observing EOS and for adding capabilities by subscription rather than intrusion. (§6.)

### 1.4 API First

**Principle:** Every capability is exposed through an explicit, versioned contract _before_ any UI consumes it. Frontends, mobile, partners, and EOS are all clients of the same contracts.

**Why:** SportsOS has many consumers (web, future mobile, venue partners, the AI layer). Designing contracts first prevents the model leaking through a screen-shaped API and makes the platform extensible without rework. (Capability Map's capabilities are the stable unit these contracts wrap.)

### 1.5 Multi-Tenant by Default

**Principle:** Every piece of data and every operation is scoped (Community / Club / Venue / Platform) from day one. Scope is a first-class part of identity, authorization, and the event envelope — never bolted on later.

**Why:** SportsOS is thousands of independent communities sharing one platform. Tenancy retrofitted onto a single-tenant design is a notorious rewrite. Building scope into the (Capability × Scope × Role) model and the event envelope from the start makes isolation and future enterprise tenancy a configuration, not a migration. (§8; Capability Map §7.)

### 1.6 Replaceable Infrastructure

**Principle:** Generic, external capabilities (payments processing, email/SMS/push, object storage, maps, LLM providers, search engine) sit behind ports/anti-corruption boundaries. The domain depends on _our_ abstractions, never a vendor's model.

**Why:** Vendors change, prices change, better options appear, and some are strategically generic (Domain Model: Payments/Identity are "buy, wrap"). Wrapping them means a provider swap touches one adapter, not the domain. It also keeps the high-stakes generic domains (money) isolated behind clean seams. (§3, §9.)

### 1.7 Sync vs Async by Default-Rule

**Principle:** **Synchronous** only when the caller genuinely needs an immediate answer to proceed (reads, validations, in-aggregate commands). **Asynchronous (events)** for cross-context reactions, fan-out, and anything that can be eventually consistent. When in doubt, async.

**Why:** Synchronous cross-context calls create temporal coupling and cascading failure; most of the business is naturally eventual (a payment succeeding _later_ confirms a registration). Defaulting to async keeps contexts independently available and resilient; reserving sync for true read-time needs keeps UX crisp. (§5.)

### 1.8 Modular Monolith First, Service-Ready Later

**Principle:** Ship as a **single deployable, internally modular** system with strict module boundaries, in-process (but explicit) communication, and the event backbone present from day one. Extract a module into its own service only when a real scaling/ownership pressure justifies it.

**Why:** Microservices' cost (distributed transactions, network failure modes, operational overhead, eventual-consistency everywhere) is paid up front and is crippling for a small team pre-scale. A disciplined modular monolith gives 90% of the boundary benefits at 10% of the cost, and — because boundaries and the event backbone already exist — extraction later is a deployment change, not a rewrite. (§2, §10, §12; ADR-0001.)

### 1.9 Invariants in Aggregates, Coordination in Sagas, Intelligence in EOS

**Principle:** Three separable layers. Business rules live transactionally inside aggregates; multi-context workflows are coordinated by sagas that hold no invariant; intelligence observes and (within rules) acts.

**Why:** This separation is what lets each layer evolve independently — you can add a saga or deepen EOS without touching domain rules, and you can change a rule without rewriting coordination. It is the structural reason the platform can evolve for years. (Event Storming §5, §9.)

---

## 2. Architectural Style

SportsOS adopts a **Domain-Driven, Event-Driven Modular Monolith with Hexagonal internals and CQRS-readiness**. Each ingredient is chosen for a specific reason; together they form a coherent style.

### 2.1 Modular Monolith *(the deployment & boundary choice)*

A **single deployable** composed of **strictly bounded modules**, one per bounded context (§4). Modules communicate through **explicit in-process contracts and the event backbone** — never by sharing each other's internal models or data.

- **Why it fits SportsOS:** Pre-scale, the dominant risks are _time-to-value_ and _model coherence_, not horizontal scale. A modular monolith optimizes both: one thing to deploy, debug, and reason about, while preserving the bounded-context discipline that protects the domain. The boundaries are real (enforced in code structure and dependency rules), so the "monolith" is modular in fact, not just in aspiration. Extraction to services is available _when earned_ (§10), not as a founding tax. (ADR-0001; §12.)

### 2.2 Event-Driven Architecture *(the integration choice)*

Contexts publish **domain events** (within-context facts) and **integration events** (cross-context, published-language facts) onto a **backbone** (§6). Cross-context flow is **choreography** by default; **sagas/process managers** coordinate the multi-step, multi-context workflows (Event Storming §5).

- **Why it fits SportsOS:** The business is reactive and the contexts are autonomous. EDA is what lets Activity, Competition, Venue, Payments, Notifications, Reputation, and EOS collaborate without coupling — and it is the substrate the EOS layer observes. Crucially, the backbone exists **inside the monolith from day one** (in-process dispatch), so the integration style doesn't change when modules later become services. (ADR-0002.)

### 2.3 Domain-Driven Design *(the modelling choice)*

Bounded contexts, aggregates, value objects, domain events, and the Ubiquitous Language (Domain Model) are the organizing structure of the code and the contracts. Module = context; aggregate = consistency boundary; event = published fact.

- **Why it fits SportsOS:** The differentiating complexity is in the domain (competition, scheduling, membership, money meaning). DDD keeps that complexity modelled explicitly and bounded, so it stays maintainable as it grows. It also gives a shared language across product, engineering, and the AI prompts.

### 2.4 Hexagonal / Clean Architecture *(the internal-structure choice)*

Inside each module: a **domain core** (entities, value objects, invariants, domain services) with **no outward dependencies**, surrounded by **ports** (interfaces the core needs) and **adapters** (implementations for persistence, external systems, transport). Dependencies point **inward**.

- **Why it fits SportsOS:** It operationalizes "Domain First" and "Replaceable Infrastructure." The core knows nothing of Postgres, a payment vendor, or HTTP — those are adapters behind ports. This is what makes infrastructure swappable, the domain unit-testable in isolation, and the generic domains (payments) cleanly wrapped. (ADR-0004.)

### 2.5 CQRS-Readiness *(an option, not a mandate)*

The platform is **structured so command paths and read paths can diverge** when needed: reads are served by **purpose-built read models** (the green "read models" of Event Storming) projected from events; writes go through aggregates. V1 may serve many reads directly from the write model — but the seam exists, so heavy read surfaces (discovery feeds, dashboards, standings) can adopt dedicated read models **without re-architecture**.

- **Why it fits SportsOS:** Some surfaces are read-heavy and fan-out-shaped (discovery, analytics, EOS), others are write-correctness-critical (registration, payment). Full CQRS everywhere is over-engineering on day one; _readiness_ lets us apply it surgically where load demands. (ADR-0005; §12 "no premature optimization.")

> **Why this combination and not something simpler or grander:** A plain CRUD monolith would couple contexts and starve the EOS vision of an event stream. Full microservices + event sourcing + CQRS everywhere would impose distributed-systems cost on a pre-product-market-fit team. This style sits exactly where SportsOS is: **strong boundaries and an event spine now, distribution and read-model specialization later, when earned.**

---

## 3. System Context

The actors who use the platform and the external systems it integrates. (Human actors are the personas of the Capability Map; external systems are all **wrapped behind ports** per §1.6.)

### 3.1 Human & Machine Actors

| Actor | Interacts to… |
|---|---|
| **Player** | Discover, join communities, register/pay for events, converse, build reputation. |
| **Organizer** | Run communities/events/tournaments, collect payments, schedule, communicate. |
| **Club Admin** | Operate clubs, manage membership/dues, field teams. |
| **Coach** | Manage teams/rosters, communicate, run sessions. |
| **Venue Owner** | List venues, manage availability/bookings, settle. |
| **Referee / Official** | Set availability, accept assignments, submit results. |
| **Platform Admin** | Trust & safety, disputes, policy, support, platform health. |
| **EOS / AI (machine principal)** | Observe the event stream; issue drafted/supervised commands **as a constrained principal under RBAC** (§7). |
| **Partner / External Client (future)** | Venue networks, federations, integrations consuming the public API. |

### 3.2 External Systems (each behind a port / adapter)

| External System | Role | Boundary discipline |
|---|---|---|
| **Payment Provider(s)** | Card/processing, payouts, refunds execution. | Anti-corruption layer; domain owns the _meaning_ of Payment, vendor owns processing. The single true money-movement system. |
| **Email / SMS / Push providers** | Notification delivery channels. | Behind a Notifications delivery port; channels swappable/additive. |
| **Object Storage** | Media/file storage (images, documents). | Behind a storage port; sanitized, access-controlled. |
| **Maps / Geocoding** | Address→location, distance for discovery. | Behind a location port; provider swappable. |
| **LLM Providers (OpenAI / Anthropic / Gemini)** | The reasoning substrate for the EOS layer. | Behind an AI-provider port; **multiple providers, swappable** — never a hard dependency on one. |
| **Vector / Semantic Search (Qdrant)** | Embeddings for semantic discovery & EOS retrieval. | Behind a search/retrieval port. |
| **Search Engine** | Full-text/faceted discovery. | Behind a search port; engine swappable. |
| **Identity Provider(s) (future SSO)** | External authentication. | Behind the Identity port; internal identity model insulated. |
| **Realtime Transport** | Live messaging / live updates delivery. | Behind a realtime port. |
| **Observability / Telemetry sinks** | Logs, metrics, traces export. | Behind cross-cutting adapters (§9). |

> **Context principle:** No external system's model is allowed inside the domain. Every one is a **replaceable adapter** (§1.6). This is what lets SportsOS change vendors, add a second payment provider, or swap an LLM without disturbing the core.

---

## 4. High-Level Platform Modules

The bounded contexts (Domain Model §7) become **platform modules** — units of ownership and boundary inside the modular monolith. Each has clear **responsibilities**, **ownership** (the aggregates/data it solely controls), and **dependencies** (what it consumes, always via contracts/events — never via another module's internals).

| Module | Responsibilities | Owns (sole authority) | Depends on (via contract/events) |
|---|---|---|---|
| **Identity & Access** | Authentication, Users, Roles, RBAC evaluation, verification, scope grants. | User, Role grants, sessions, the (Capability × Scope × Role) authority. | — (foundational; everyone depends on it) |
| **Community** | Communities, Clubs, Teams, Memberships, Invitations, Rosters. | Community/Club/Team/Membership aggregates. | Identity (actors/roles). |
| **Activity (Events)** | Single events, registrations, waitlists, capacity. | Event aggregate (incl. Registrations/Waitlist). | Community (hosting/roles), Venue (booking), Payments (paid reg), Notifications. |
| **Competition** | Tournaments, formats, fixtures, brackets, standings, results. | Tournament aggregate (incl. Fixtures/Standings). | Community/Teams, Venue (slots), Officiating (officials), Payments (entry). |
| **Venue & Booking** | Venues, availability, bookings, conflict prevention. | Venue aggregate (incl. Bookings/Availability). | Identity (owners), Payments (booking pay). |
| **Officiating** | Official availability/qualifications, assignments. | Assignment aggregate, official availability. | Identity (officials), Competition (fixtures). |
| **Payments (Commerce)** | Money meaning, collection, refunds, dues, settlement/payout. | Payment aggregate, Dues, Payout. | External payment provider (ACL); originating causes (by identity). |
| **Communication** | Channels, messages, announcements, moderation hooks. | Channel/Message aggregates. | Parent objects (for membership/visibility), Identity. |
| **Notifications** | Event→notification translation, preferences, multi-channel delivery. | Notification, preferences. | The event backbone (all contexts), delivery providers. |
| **Discovery & Search** | Indexing & query of the public surface; recommendations surface. | Search/read indexes (projections). | The event backbone; Reputation/EOS signals. |
| **Reputation** | Derive reliability/conduct/skill signals from events. | Reputation/Skill projections. | The event backbone (observe-only). |
| **Analytics** | Operational/competition dashboards & reporting projections. | Analytics read models. | The event backbone (observe-only). |
| **Sports Intelligence (EOS)** | Observe stream; generate insights/recs; draft & (supervised) execute. | Its own insight/recommendation/action-log models. | The event backbone (read); all modules' **public contracts** (to issue commands); LLM/search ports. |
| **Administration** | Trust & safety, disputes, policy, audit, support tooling. | Dispute, moderation case, audit, policy. | All modules (operator capabilities under RBAC), the event backbone. |

### Ownership & dependency rules (enforced, not aspirational)

- **Single-writer per aggregate.** Exactly one module owns each aggregate and is the only writer. Others reference it **by identity** and react to its events. (Domain Model §5.)
- **No shared internal models.** A module never imports another's domain types or reads another's storage. Cross-module needs are met by **published contracts** (sync) or **events** (async).
- **Downstream consumers depend on nothing core.** Discovery, Reputation, Analytics, EOS are pure consumers of the backbone; nothing in the core depends on them, so they evolve/replace freely. (Capability Map §4.)
- **Identity is the one shared kernel** — a minimal, stable notion of User/Role/Scope every module conforms to (Domain Model §8).

---

## 5. Module Communication

Every cross-module interaction is classified **sync** or **async** by the §1.7 rule, with an explicit **reason**, the **event(s)** involved, the **owner**, and a **failure strategy**. (Event names per Domain Model §6 / Event Storming.)

> Default: **async/events**. Sync is the exception, used only for read-time needs and in-scope validations.

| Interaction | Sync/Async | Reason | Events / Contract | Owner | Failure strategy |
|---|---|---|---|---|---|
| Authorize any command | **Sync** | Caller needs an immediate allow/deny to proceed. | RBAC check contract (Capability × Scope × Role). | Identity & Access | Deny-by-default; fail closed. |
| Publish event → notify matched players | **Async** | Fan-out; not on the critical path of publishing. | `EventPublished` → Notifications/Discovery react. | Activity (emit) | Retry; dead-letter (§6); publishing succeeds regardless. |
| Register (paid) → confirm | **Async (saga)** | Registration & Payment are separate aggregates; eventual by nature. | `PlayerRegistered`→`PaymentSucceeded`→`RegistrationConfirmed`. | Activity + Payments (saga) | Compensate: release slot, promote waitlist (§5 saga, Event Storming §5.1). |
| Initiate payment | **Sync to provider, async result** | Authorization needs a call; final outcome arrives async (webhook). | `PaymentInitiated`→`PaymentSucceeded`/`Failed`. | Payments (ACL to provider) | Idempotent per cause; retries; failure → compensation. |
| Schedule fixture → book venue | **Async (saga)** | Cross-context, can be eventually consistent; venue may reject. | `FixtureScheduled`→`BookingRequested`→`VenueBooked`/reject. | Competition + Venue (saga) | Re-attempt alt slot; else mark Unscheduled, surface to organizer. |
| Check venue slot availability at confirm | **Sync** | Must know _now_ if the slot is still free to avoid double-book. | Availability read (read model). | Venue & Booking | On conflict, reject + offer alternatives. |
| Schedule fixture → assign official | **Async (saga)** | Human-in-loop, time-bounded. | `OfficialAssignmentOffered`→`Accepted`/`Declined`. | Officiating + Competition (saga) | Offer next-best; escalate/expire. |
| Any significant event → notification | **Async** | Pure reaction, preference-gated, off critical path. | `<AnyEvent>` → `NotificationRequested`→`Delivered`. | Notifications | Retry per channel; dead-letter; essential notices prioritized. |
| Any event → discovery/reputation/analytics/EOS | **Async** | Downstream observation; never blocks the emitter. | The published backbone. | Each consumer | Consumer-side retry; replay from backbone; no back-pressure on core. |
| EOS issues a drafted/supervised action | **Sync command, through the aggregate** | The owning aggregate must validate it like any command. | `AIActionApproved`/`Executed` + the underlying command. | Owning module (validates); EOS (requests) | Aggregate rejects if invariant/RBAC fails; EOS cannot bypass. |
| Read a dashboard / feed / standings | **Sync (read model)** | Read-time UX need. | Projection query (CQRS-ready). | The owning read model | Serve cached/last-known; degrade gracefully. |

### Communication principles

- **Events are facts, commands are requests.** A module emits events about what _happened_ in it; it never commands another module's internals — it asks via that module's contract (and that module decides).
- **No synchronous cross-context chains on write paths.** A write may emit events that trigger async reactions, but it does not block on a chain of other contexts. This bounds failure blast-radius.
- **Sagas own the only multi-step cross-context coordination**, and every saga step has a compensation (Event Storming §5). No distributed transactions (§12).

---

## 6. Event Backbone

The event backbone is the platform's spine: the mechanism by which modules publish facts and react to each other. It exists **in-process from day one** (a dispatcher within the monolith) and is designed so it can later be backed by a durable message broker **without changing module code** — the contract (publish/subscribe a typed, enveloped event) is stable; the transport behind it is an adapter (§1.6, §10).

### 6.1 Domain Events vs. Integration Events

- **Domain Events** — facts meaningful **within** a single context, used for that context's own consistency and read models. May be fine-grained and may evolve freely. (e.g., internal `WaitlistRecomputed`.)
- **Integration Events** — the **published language** between contexts (Event Storming §4): the high-fan-out, cross-context facts (`PaymentSucceeded`, `EventPublished`, `VenueBooked`, …). These are a **contract** and evolve conservatively.

> Rule: a module is free to refactor its domain events; it must treat its integration events as a public API.

### 6.2 Event Contracts

Every event carries the standard **envelope** (Event Storming §7): Event ID, Name + **Version**, Occurred-At, **Actor**, **Correlation ID**, **Causation ID**, **Tenant/Scope**, Subject reference(s), and a domain-meaningful payload (no vendor/implementation leakage). This envelope is what makes ordering, idempotency, multi-tenancy, audit, and EOS observation tractable.

### 6.3 Ordering

- **Per-aggregate ordering is guaranteed** (events from one aggregate are consumed in the order they occurred — the only ordering the domain actually requires).
- **Global ordering is NOT assumed** — it doesn't scale and the business rarely needs it. Where a process needs sequence across aggregates, the **Correlation/Causation IDs + saga state** provide it, not a global clock.

### 6.4 Idempotency

- **Consumers are idempotent on Event ID** (and, for money, idempotent on **cause identity** — Domain Model §9.31): processing the same event twice has the same effect as once. This is mandatory because at-least-once delivery (below) implies duplicates.

### 6.5 Retries

- **At-least-once delivery** with **bounded, backoff retries** for transient consumer failures. Because consumers are idempotent, retries are safe. Producers never block on consumer success (async reactions).

### 6.6 Dead-Letter Strategy (conceptual)

- An event that repeatedly fails a consumer after its retry budget is **moved aside (dead-lettered)** rather than blocking the stream or being lost. Dead-lettered events are **observable, alertable, and replayable** once the cause is fixed. The core never stalls because one consumer is unhealthy.

### 6.7 Versioning

- **Additive, backward-compatible by default** (new optional fields; never repurpose/remove within a version). **Breaking change ⇒ new version**, old and new coexisting through a deprecation window; consumers declare the version they understand. **Integration events evolve most conservatively** (they're the published backbone). (Event Storming §7; ADR-0002.)

> **Why a backbone, not point-to-point calls:** point-to-point couples producers to every consumer and collapses under fan-out; a backbone lets any number of consumers (including future ones and EOS) subscribe without the producer knowing or caring. This is the structural enabler of "add capabilities by subscription" (§10, Event Storming §9).

---

## 7. AI / EOS Placement

The **Sports Intelligence (EOS)** module is placed **at the top of the dependency graph, downstream of everything, depended-upon by nothing in the core.** This placement is the architectural expression of "AI as Observer" (§1.2).

### 7.1 Where EOS sits

- A **distinct module** that **subscribes to the event backbone** (read side) and **calls other modules' public contracts** (action side). It sits _beside_ the core, never _inside_ it. It is the only module that may depend on _all_ others — and nothing core depends on it.

### 7.2 What it observes

- The **published integration events** (§6.1) and **read models** it is entitled to see (scope/RBAC-bounded — §8). From these it builds its own insight/recommendation/retrieval models (using LLM and vector-search ports — §3). It observes the **EOS observation layer** mapping of Event Storming §8 (every event family → knowledge, recommendation, draft, supervised action).

### 7.3 What it owns

- **Only its own derived state**: insights, recommendations, embeddings/retrieval indexes, and an **action log** (`AIActionDrafted` / `Approved` / `Executed`). It owns **no business aggregate** and **no core invariant**.

### 7.4 What it cannot do

- It **cannot mutate another module's state directly**, **cannot bypass any domain invariant or RBAC rule** (Domain Model §9.39), and **cannot see across privacy/scope boundaries** (Domain Model §9.38). Every action it takes is a **command the owning aggregate validates** exactly as if a human issued it. A drafted schedule still cannot start a tournament without a valid bracket; an auto-refund still cannot violate policy.

### 7.5 How it requests actions (the autonomy ladder, Capability Map §6)

1. **Answer** — read-only Q&A and insight; no state change.
2. **Draft** — produces a concrete proposed command (`AIActionDrafted`); a **human approves** (`AIActionApproved`) before it executes.
3. **Supervised Action** — for capabilities/scopes where the lower rungs are trusted and policy permits, EOS issues the command itself (`AIActionExecuted`) — but **still through the owning aggregate under RBAC**, **logged, attributable, overridable**.

### 7.6 How humans remain in control

- **EOS is a principal** under the (Capability × Scope × Role) model: it is _granted_ capabilities in scopes and can do nothing a human in that scope couldn't (§8; Capability Map §7).
- **Autonomy is opt-in, per capability and per scope**, and advances one rung at a time as trust is earned.
- **Everything is audited** (`AIAction*` events) and **supervised actions are reversible/overridable**.
- **EOS is removable**: disable it and every flow in Event Storming §3 still runs by human action — the modular-and-replaceable guarantee, enforced architecturally. (ADR-0006; §12 "no AI-controlled workflows.")

---

## 8. Multi-Tenancy

SportsOS is multi-tenant **by default** (§1.5). Tenancy is a property of identity, authorization, data, and the event envelope — present from the first commit.

### 8.1 Tenancy model

- The natural tenant units are the **Scopes** of the Capability Map: **Community, Club, Venue, and Platform**. A User is global (one human, one identity) but **participates within scopes**; data and operations belong to a scope. (This is "shared-platform, scoped-data" tenancy, not separate deployments per customer.)

### 8.2 Isolation model

- **Logical isolation by scope**: every aggregate, event, and read model is **tagged with its owning scope** (the Tenant/Scope field of the event envelope — §6.2). All queries and all authorization decisions are **scope-filtered**. A community can never read or affect another's data.
- **Defense in depth**: isolation is enforced at the authorization layer (RBAC), the data-access layer (scope filters are mandatory, not optional), and the event layer (scope-tagged). No single point enforces it alone.

### 8.3 Authorization boundaries

- The **(Capability × Scope × Role)** triad (Capability Map §7) is the authorization contract: an action is allowed only if the actor holds a Role granting the capability **in that scope**. Grants never leak across scopes (Domain Model §9.3). Separation-of-duties and least-privilege are expressible in the model.

### 8.4 Scope propagation

- Scope flows through the **entire request and event lifecycle**: established at authentication (which scopes the actor holds), carried on every command, stamped onto every emitted event (envelope), and propagated into every read model and saga. **EOS inherits the requesting actor's scope** and can see nothing beyond it. This end-to-end propagation is what makes isolation reliable rather than incidental.

### 8.5 Future enterprise support

- Because scope is first-class, **enterprise tenancy** (a federation, a large club network, or a white-label partner wanting stronger isolation) is an **extension, not a rewrite**: introduce a higher-level scope (e.g., "Organization") above Communities/Clubs, with its own roles and, if required, **physical isolation** (dedicated storage/keys) for a specific tenant — all behind the same scope abstraction. The logical model is unchanged; only the isolation strength varies by tenant tier. (ADR-0003.)

---

## 9. Cross-Cutting Concerns

Concerns that span all modules. Each is provided as a **platform capability behind a port** (§1.6) so it is consistent across modules and replaceable.

| Concern | Approach (conceptual) |
|---|---|
| **Logging** | Structured, leveled logs with the standard context (correlation ID, actor, scope) on every entry — so a business process is traceable end to end across modules and sagas. |
| **Observability** | Metrics, traces, and the event stream itself as first-class signals. Correlation/Causation IDs (§6.2) make distributed-looking flows traceable even in the monolith — and unchanged when modules become services. |
| **Caching** | Behind a cache port; applied to read models and hot reads (discovery, availability, standings). Cache is an optimization on the CQRS-ready read side, never a source of truth; invalidated by events. |
| **Configuration** | Environment-driven, never hard-coded (master standard). Per-environment, per-tenant overrides where needed; config is injected, not embedded. |
| **Secrets** | Never in code or events. Provided via a secrets port (vault/manager); rotated; least-privilege access. Payment/LLM credentials live only in their adapters. |
| **Feature Flags** | First-class, scope-aware flags gate capability rollout (and EOS autonomy rungs per scope — §7). Enables progressive delivery without branching the architecture. |
| **Search** | Behind a search/index port; fed by event projections (Discovery module). Engine swappable; semantic search adds a vector port alongside (§3) without changing callers. |
| **Media** | Behind a storage port; uploads **sanitized and access-controlled** (OWASP/master security standard); served via signed, scope-checked access. |
| **Notifications** | A module (§4) + delivery ports per channel; preference- and scope-aware; driven entirely by events (Event Storming §3.14). |
| **Audit** | Sensitive actions (money, access changes, trust & safety, EOS supervised actions) emit immutable **audit events** with full envelope — the basis for compliance and dispute resolution. Audit is derived from the event backbone, not a bolt-on. |
| **Rate Limiting** | At the API edge and on sensitive operations (auth, payments, messaging) — scope- and actor-aware (master security standard). Protects against abuse and runaway EOS/automation. |
| **Localization** | Money/Currency, Address/Location, Time Slot, Season are localization-ready value objects (Domain Model §4); content and formatting are locale-aware. Multi-currency/timezone is structural, even if V1 ships a subset. |
| **Accessibility** | WCAG-AA target (PRD §8) owned at the API-contract and frontend layers; contracts expose the semantics (labels, states) that accessible clients need. |

> **Principle:** cross-cutting concerns are **platform services behind ports**, not copy-pasted per module. This keeps them consistent, swappable, and out of the domain core.

---

## 10. Scalability Roadmap

The same architecture carries SportsOS from a laptop to global scale **without a rewrite**, because the boundaries (modules), the spine (event backbone), the read/write seam (CQRS-readiness), and the vendor seams (ports) are present from the start. Scaling is **changing what's behind the seams**, not moving the seams.

| Stage | Shape | What changes | What does NOT change |
|---|---|---|---|
| **Developer Laptop** | Single process; in-memory/in-process event dispatch; one local datastore; external systems stubbed behind ports. | Everything runs locally; adapters point at fakes/local. | Module boundaries, contracts, event envelope, RBAC/scope model. |
| **Single Server** | One deployed modular monolith; one managed datastore; real external adapters (payments, email) wired. | Adapters point at real providers; backbone still in-process. | Same code, same boundaries, same events. |
| **Cloud** | Monolith horizontally replicated behind a load balancer; managed datastore + cache + object storage; **event backbone backed by a durable broker** (the dispatcher port swapped from in-process to broker-backed). | Backbone transport becomes durable/async across instances; read models get dedicated caches. | Modules, contracts, sagas, EOS placement — untouched (the swap is an adapter change, §6). |
| **High Growth** | Hot modules get **dedicated read models** (CQRS applied where load demands — discovery, standings, analytics); heavy consumers (Notifications, Discovery, EOS) scale independently; **a pressured module is extracted into its own service** — possible precisely because its boundary and event contracts already exist. | Selective CQRS; selective service extraction; independent scaling of consumers. | The domain core and its invariants; the published event language; the tenancy model. |
| **Global Scale** | Multi-region; regional data residency via the **scope/tenant** model (§8); per-tenant physical isolation for enterprise tiers (§8.5); providers regionalized behind the same ports. | Regional routing, data residency, isolation strength per tenant tier. | The logical architecture — same modules, same backbone, same contracts. |

> **The roadmap's whole point:** every stage is a **change behind a seam that already exists**. Modular-monolith→services is a deployment change (boundaries pre-exist). In-process→broker is an adapter swap (the backbone contract pre-exists). Single→multi-region is a tenancy configuration (scope is first-class). This is what "design a platform that can evolve for years" means concretely. (§12 "no premature optimization": we build the _seams_ now, not the scaled implementations.)

---

## 11. Architecture Decision Records

Major decisions introduced by this document, recorded as ADRs under `docs/adr/`. Each states context, decision, and rationale; full text in the linked files.

| ADR | Decision | Rationale (one line) |
|---|---|---|
| **ADR-0001** | **Modular Monolith first, service-ready later.** | Strong boundaries + one deployable gives boundary benefits without distributed-systems cost; extraction is earned, not founding. (§1.8, §2.1, §12) |
| **ADR-0002** | **Event-driven backbone from day one (in-process, broker-ready).** | The reactive business + autonomous contexts + observing EOS require an event spine; building it now (even in-process) avoids a later integration rewrite. (§2.2, §6) |
| **ADR-0003** | **Multi-tenant by default with scope as a first-class concept.** | Tenancy retrofitted is a rewrite; scope in identity/authz/data/events from the start makes isolation and enterprise tenancy configuration, not migration. (§1.5, §8) |
| **ADR-0004** | **Hexagonal/Clean internals with ports for all external systems.** | Operationalizes Domain-First and Replaceable-Infrastructure; vendors and transports become swappable adapters. (§2.4, §3, §9) |
| **ADR-0005** | **CQRS-readiness, not CQRS-everywhere.** | Keep the command/read seam so heavy read surfaces can specialize later; avoid the cost of full CQRS before load justifies it. (§2.5, §10, §12) |
| **ADR-0006** | **AI/EOS as a constrained observer-principal, never an owner.** | Keeps the volatile AI layer modular, replaceable, and safe; humans stay in control via RBAC, approval rungs, audit, and removability. (§1.2, §7, §12) |
| **ADR-0007** | **Sagas for cross-context workflows; no distributed transactions.** | Coordinate multi-context processes with explicit compensation; avoid 2PC's coupling and fragility. (§5, §12; Event Storming §5) |

> ADRs are immutable once accepted; a later decision supersedes (never edits) an earlier one, preserving the decision history.

---

## 12. Trade-offs

Explicit reasoning for the most consequential "why NOT" choices. Naming the roads not taken is how the architecture stays honest and how future contributors understand the constraints they're inheriting.

### 12.1 Why NOT microservices today

Microservices solve **organizational and scaling** problems SportsOS does not yet have, while imposing costs it cannot yet afford: distributed transactions, network failure modes everywhere, operational/observability overhead, and eventual consistency forced into _every_ interaction. Pre-scale, this slows delivery and multiplies failure modes for no benefit. The **modular monolith** captures the real prize — strong bounded-context boundaries and an event backbone — at a fraction of the cost, and because those boundaries and contracts are real, **extraction to services is available when a genuine pressure (team size, independent scale) appears** (§10). We pay for distribution when it buys something, not before. (ADR-0001.)

### 12.2 Why NOT distributed transactions

Two-phase commit across contexts couples their availability (a slow/failed participant stalls the whole transaction), scales poorly, and is fragile exactly where SportsOS is most critical (money). The business is **naturally eventual** — a payment succeeds and _then_ a registration confirms. We therefore coordinate cross-context workflows with **sagas + explicit compensation** (§5; Event Storming §5): each aggregate keeps its own transactional invariant; the saga reconciles them and **undoes safely on failure** (release the slot, promote the waitlist, refund the hold). This is more honest about the domain and far more resilient. (ADR-0007.)

### 12.3 Why NOT AI-controlled workflows

Letting AI _own_ business workflows would make the most probabilistic component authoritative over the least-forgiving operations (money, schedules, access). That is unacceptable for a platform organizers depend on. Instead, **AI is a constrained observer-principal** (§7): it observes, recommends, drafts, and — only where trusted and permitted — executes, but **always as a command the owning aggregate validates under RBAC**, **always audited, always overridable, always removable**. Autonomy is earned one rung at a time, per capability and scope. The domain rules bind AI exactly as they bind humans; AI can never bypass them. (ADR-0006.)

### 12.4 Why NOT event sourcing as the primary persistence model

Although SportsOS is event-_driven_, it does **not** make event sourcing its primary store. Event sourcing adds real cost — rebuild/projection complexity, schema-evolution of historical events, snapshotting, and a steep learning curve — that is not justified as a blanket choice, and it risks slowing the core where simple state-based persistence is perfectly correct. Instead: **state-based persistence is the default**, while the **event backbone carries integration and the audit/observation stream** (§6), and **CQRS-readiness** (§2.5) lets specific surfaces adopt event-projected read models where they pay off. We get the _benefits_ of events (integration, audit, EOS feed) without imposing event sourcing's _costs_ everywhere. Specific aggregates may adopt event sourcing later **behind their port** if their needs warrant — a local choice, not a platform mandate. (ADR-0005.)

### 12.5 Why NOT premature optimization

Every "scaled" mechanism (broker-backed backbone, dedicated read models, service extraction, multi-region) is **deferred until its pressure is real** — but its **seam is built now** (ports, boundaries, event contracts, scope). This is the deliberate distinction: we invest early in **the seams that are expensive to add later** (boundaries, tenancy, the event spine) and we defer **the implementations that are cheap to swap in behind those seams** (the broker, the read models, the regions). Optimizing implementation before load is waste; omitting the seams is a future rewrite. We do neither. (§10; runs through every ADR.)

---

_End of Architecture v1.0 and of Milestone 0. This document designs the platform's shape only — principles, style, boundaries, communication, evolution. It contains no database tables, no endpoints, and no code. It must remain faithful to `prd.md`, `domain-model.md`, `capability-map.md`, and `event-storming.md`, and it governs the implementation phases that follow. Decisions are recorded as ADRs under `docs/adr/`._
