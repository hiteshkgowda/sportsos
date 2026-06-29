# SportsOS — Capability Map

**Status:** Draft v1.0
**Phase:** Milestone 0 — Architecture & Product Definition
**Owner:** Architecture / Product
**Last updated:** 2026-06-29

> This document defines the **functional capability model** of SportsOS — the stable map of _what the platform can do_, independent of how it is built or what the UI looks like. It sits between the `prd.md` (what we're building and why) and the `domain-model.md` (the business concepts) on one side, and the forthcoming `architecture.md` / `api.md` (how) on the other.
>
> It contains **no APIs, no database design, and no implementation**. Capabilities here are business abilities, not endpoints, screens, or services. The capability map is a planning and authorization artifact: it guides architecture decomposition, sequencing, and RBAC design.
>
> Source documents: `prd.md`, `domain-model.md`.

---

## 1. Purpose of the Capability Map

### Why capabilities, not features

A **capability** is a stable statement of _what the business can do_ — an ability the platform possesses, expressed in the Ubiquitous Language, that endures across redesigns, technologies, and roadmaps. A **feature** is one concrete, time-bound expression of a capability in the product — a screen, a button, a flow, a release.

The distinction matters for three reasons:

1. **Stability vs. churn.** "Run a Tournament" is a capability that will exist for the life of SportsOS. "The new bracket builder with drag-and-drop seeding" is a feature that may be redesigned five times. Architecture and authorization must be anchored to the things that don't move — capabilities — not the things that do — features.

2. **Capabilities map to boundaries; features map to UX.** A capability cleanly traces to a Bounded Context, a set of aggregates, and a body of invariants from the Domain Model. A feature is a slice of UX that may span several capabilities. Decomposing the system by capability gives durable service and ownership boundaries; decomposing by feature produces a brittle, screen-shaped architecture.

3. **Capabilities are the natural unit of permission.** Authorization is fundamentally about "may this actor exercise this ability in this scope?" That is a capability question, not a feature question. Modeling capabilities now (and treating each as a permission unit — see §7) means RBAC is designed against stable abilities rather than ephemeral UI.

### What this map is used for

- **Architecture decomposition** — capabilities cluster into domains that align with Bounded Contexts, informing service and module boundaries.
- **Sequencing** — capabilities are classified MVP / Growth / Scale / EOS (§5), giving a build order grounded in dependency and value, not feature wish-lists.
- **Authorization design** — each leaf capability is a permission unit (§7) that RBAC will later grant to Roles in scopes.
- **AI planning** — each capability carries an AI overlay (§6) describing how intelligence assists, recommends, and (eventually) automates it.

### What this map is *not*

It is not a feature backlog, a screen inventory, an API surface, or a service catalogue. It deliberately stops at "what the platform can do." The "how" lives downstream.

---

## 2. Capability Hierarchy

Capabilities are organized into **Capability Domains** that align with the Bounded Contexts of the Domain Model. Each domain holds **Business Capabilities** (the major abilities), which decompose into **Sub-Capabilities** (the granular, permission-sized leaves). Everything is phrased as a business ability — never a UI element.

> Notation: each domain maps to one or more Bounded Contexts (BC). Sub-capabilities are the units later treated as permissions (§7).

### 2.1 Identity Domain  *(BC: Identity & Access)*

The foundation of who an actor is and what capacities they hold.

- **Establish Identity** — register an account; verify contact details; recover access.
- **Manage Profile** — maintain sporting profile (sports, Skill Level, location, preferences); control personal-data visibility.
- **Hold Roles** — acquire and act in Roles across scopes (a User may be Player here, Organizer there).
- **Govern Access** — grant/revoke Roles within a scope; enforce that abilities require the right Role in the right scope (the RBAC substrate).

### 2.2 Community Domain  *(BC: Community)*

The formation and operation of social/organizational units and belonging.

- **Operate a Community** — create, configure (visibility, membership model, rules), and archive a Community.
- **Manage Membership** — request/invite/approve/remove members; assign Community Roles; manage member directory.
- **Operate a Club** — found and run a Club; manage recurring Dues obligations; present club identity across Seasons.
- **Operate Teams** — form Teams; manage Rosters and Team Roles (Captain, Coach, Player); link Teams to Clubs and Competitions.
- **Extend & Accept Invitations** — issue invitations; accept/decline; handle join Requests.

### 2.3 Activity Domain  *(BC: Activity / Events)*

Single sporting activities and participation in them.

- **Run an Event** — draft, publish, configure (capacity, Skill Level, pricing, cancellation policy), and progress an Event through its lifecycle; cancel per policy.
- **Manage Participation** — accept Registrations; enforce capacity; operate the Waitlist and promotion; handle withdrawals; record check-in/attendance.
- **Participate** — discover, register for, and withdraw from an Event as a Player or Team.

### 2.4 Competition Domain  *(BC: Competition)*

Multi-stage competition — the differentiating core.

- **Run a Tournament** — create and configure a Tournament (Format, entrants window, rules); open/close entry; settle and conclude.
- **Generate Structure** — produce a valid Bracket/schedule from Format and entrants (a Tournament cannot start without this).
- **Schedule Fixtures** — schedule and reschedule Fixtures against time, Venue, and Official constraints without conflict.
- **Record Results & Progression** — enter Results; derive Standings; advance rounds; conclude the Tournament.
- **Enter Competition** — register a Team/Player as an entrant (with entry payment).

### 2.5 Venue Domain  *(BC: Venue & Booking)*

Supply of physical space and reservation against it.

- **Operate a Venue** — list a Venue; maintain facilities and pricing; publish and manage Availability (Time Slots).
- **Manage Bookings** — accept booking requests / instant bookings; confirm; prevent double-booking; cancel per policy; complete and settle.
- **Book a Venue** — request and hold a Time Slot (originated by an Event/Fixture or directly).

### 2.6 Officiating Domain  *(BC: Officiating)*

Allocation of neutral officials to fixtures.

- **Offer & Manage Assignments** — assign Officials to Fixtures; track acceptance; prevent overlap.
- **Officiate** — set availability/qualifications; accept/decline assignments; fulfil and submit Results.

### 2.7 Commerce Domain  *(BC: Payments)*

The meaning and reconciliation of money tied to causes.

- **Collect Payment** — take payment for a cause (Registration, entry, Dues, Booking, fee), idempotently per cause.
- **Manage Refunds** — issue refunds per cancellation policy; track outstanding refund obligations.
- **Manage Recurring Dues** — charge and track Club/Community Dues; flag overdue.
- **Settle & Pay Out** — settle collected funds and pay out entitled parties (Organizer, Venue Owner, Official).
- **View Financial Records** — see paid/outstanding/settled records and receipts for one's own scope.

### 2.8 Communication Domain  *(BC: Communication)*

Contextual conversation bound to operational objects.

- **Converse in Context** — participate in Channels bound to a Community/Event/Team/Tournament one belongs to.
- **Broadcast Announcements** — send one-to-many announcements from an authorized Role.
- **Direct Message** — one-to-one coordination between Users.
- **Moderate Communication** — manage/remove messages and participants within scope.

### 2.9 Notifications Domain  *(BC: Notifications)*

Turning events into timely, preference-aware messages.

- **Deliver Notifications** — translate Domain Events into multi-channel notifications.
- **Manage Notification Preferences** — per-category, per-channel opt-in/opt-out (excepting essential notices).

### 2.10 Discovery Domain  *(BC: Discovery & Search + Reputation)*

Making the network findable and identity portable.

- **Search the Public Surface** — find communities, events, tournaments, venues, and people with filters, respecting Visibility.
- **Receive Discovery & Recommendations** — be proactively surfaced relevant communities, events, players, venues, officials.
- **Carry Reputation** — accrue and present portable reliability/conduct signals and Skill Rating across contexts.

### 2.11 AI / EOS Domain  *(BC: Sports Intelligence)*

The intelligence overlay and its autonomy ladder.

- **Use the Assistant** — ask grounded questions about one's own communities, events, schedule, and money.
- **Receive Operational Intelligence** — get insights (e.g., under-subscription risk, churn risk, schedule suggestions) for one's scope.
- **Delegate Actions (progressive)** — have AI draft actions for approval, then execute routine actions under supervision (advances along the autonomy ladder; see §6).

### 2.12 Administration Domain  *(BC: Identity & Access + cross-cutting)*

Platform operation, trust, and safety.

- **Monitor Platform Health** — observe platform-wide operational and financial health.
- **Manage Trust & Safety** — handle reports, abuse, disputes, refunds-as-operator; moderate at platform scope.
- **Manage Policy & Compliance** — govern platform policy; access audit trails; manage regional compliance.
- **Support Users** — assist organizers, venues, and players from an operator capacity.

### 2.13 Analytics Domain  *(cross-cutting, downstream of the event stream)*

Visibility into the health of one's world.

- **View Operational Analytics** — dashboards for one's scope (registrations, revenue, participation, retention, utilization).
- **View Competition Analytics** — event/tournament reporting and Standings history.
- **(Future) Predictive & Benchmarking Analytics** — forecasts and comparison against peer cohorts.

> **Alignment note:** Each Capability Domain corresponds to one (or, for Discovery/Analytics, a small set of) Bounded Context(s). This is intentional: capabilities decomposed this way produce architecture boundaries that already match the domain model's consistency boundaries.

---

## 3. Persona-to-Capability Matrix

For each persona: **Core** (central to the role; the role is defined by these), **Optional** (available, situational, or a secondary role they may also hold), and **Restricted** (explicitly _not_ available to this persona — surfaced to make authorization boundaries clear).

> A reminder from the Domain Model: personas are product descriptions; the actual grant mechanism is **Roles in scopes** (§7). A single User commonly holds several personas. "Restricted" means "not granted by virtue of this persona," not "forbidden to the human" — they may hold another Role that grants it.

### 3.1 Player

| Class | Capabilities |
|---|---|
| **Core** | Establish Identity; Manage Profile; Participate (register/withdraw); Manage Participation (own registrations, waitlist position); Search the Public Surface; Receive Discovery & Recommendations; Converse in Context; Direct Message; Carry Reputation; Manage Notification Preferences; Collect Payment (as payer); View Financial Records (own); Use the Assistant (own scope); Extend & Accept Invitations (accept) |
| **Optional** | Operate Teams (as a roster member, limited); Enter Competition (as part of a Team); Officiate / Operate a Community (only if they also hold those Roles) |
| **Restricted** | Run an Event / Run a Tournament; Manage Membership; Settle & Pay Out; Offer Assignments; Monitor Platform Health; Manage Trust & Safety; Govern Access |

### 3.2 Organizer

| Class | Capabilities |
|---|---|
| **Core** | Operate a Community; Manage Membership; Run an Event; Manage Participation; Run a Tournament; Generate Structure; Schedule Fixtures; Record Results & Progression; Book a Venue; Offer & Manage Assignments; Collect Payment (as collector); Manage Refunds; Broadcast Announcements; Converse in Context; View Operational Analytics; View Competition Analytics; Use the Assistant; Receive Operational Intelligence; Extend & Accept Invitations (issue); Delegate Actions (progressive) |
| **Optional** | Operate a Club; Operate Teams; Manage Recurring Dues; Settle & Pay Out (where they are the entitled party); Moderate Communication (within their scope) |
| **Restricted** | Govern Access at platform scope; Monitor Platform Health (platform-wide); Manage Trust & Safety (operator); Manage Policy & Compliance; Operate a Venue (unless also a Venue Owner) |

### 3.3 Club Admin

| Class | Capabilities |
|---|---|
| **Core** | Operate a Club; Manage Membership (club); Manage Recurring Dues; Operate Teams; View Operational Analytics (club); Settle & Pay Out (club-entitled); Broadcast Announcements; Use the Assistant; Receive Operational Intelligence; Govern Access (within the Club scope only — appoint coaches/captains) |
| **Optional** | Operate a Community (the club's home); Run an Event / Run a Tournament (club-hosted); Enter Competition; View Competition Analytics |
| **Restricted** | Govern Access at platform scope; Monitor Platform Health; Manage Trust & Safety (operator); Operate a Venue (unless also a Venue Owner) |

### 3.4 Coach

| Class | Capabilities |
|---|---|
| **Core** | Operate Teams (manage Roster, lineup, Team Roles for assigned Teams); Converse in Context (team Channel); Broadcast Announcements (team scope); Manage Participation (availability for team activities); Use the Assistant (team scope); View Competition Analytics (own teams) |
| **Optional** | Carry Reputation (coaching reputation); Record Results & Progression (where delegated for their fixtures); Run an Event (training sessions, if granted) |
| **Restricted** | Operate a Community / Club (governance); Manage Membership (community); Settle & Pay Out; Govern Access beyond their team; Monitor Platform Health; Manage Trust & Safety |

### 3.5 Venue Owner

| Class | Capabilities |
|---|---|
| **Core** | Operate a Venue; Manage Bookings; Settle & Pay Out (venue-entitled); View Financial Records (venue); View Operational Analytics (utilization); Converse in Context (with booking organizers); Use the Assistant (venue scope); Receive Operational Intelligence (utilization/demand); Manage Refunds (venue policy) |
| **Optional** | Receive Discovery & Recommendations (demand matching); Manage Notification Preferences (booking alerts) |
| **Restricted** | Run an Event / Run a Tournament; Manage Membership; Offer Assignments; Govern Access at platform scope; Monitor Platform Health; Manage Trust & Safety |

### 3.6 Referee / Official

| Class | Capabilities |
|---|---|
| **Core** | Officiate (set availability/qualifications; accept/decline assignments; submit Results); Carry Reputation (officiating); View Financial Records (own fees); Manage Notification Preferences; Use the Assistant (own scope); Converse in Context (assigned fixtures) |
| **Optional** | Receive Discovery & Recommendations (assignment matching); Record Results & Progression (for fixtures they officiate) |
| **Restricted** | Run an Event / Run a Tournament; Offer & Manage Assignments (they receive, not offer); Manage Membership; Settle & Pay Out (platform); Monitor Platform Health; Manage Trust & Safety |

### 3.7 Platform Admin

| Class | Capabilities |
|---|---|
| **Core** | Monitor Platform Health; Manage Trust & Safety; Manage Policy & Compliance; Support Users; Govern Access (platform scope); View Operational Analytics (platform-wide); Manage Refunds (operator/dispute) |
| **Optional** | All operational capabilities in an **assistive/impersonated** capacity for support (exercised under audit, never as a shortcut around scope rules) |
| **Restricted** | Acting as a participant/organizer for personal benefit (separation of duties); bypassing domain invariants or RBAC (no capability, AI or human, may bypass §9 of the Domain Model) |

> **Matrix principle:** "Restricted" rows are as important as "Core" rows — they are the explicit negative space that authorization must enforce. The matrix is persona-level guidance; the binding grant is always Role-in-scope (§7).

---

## 4. Capability Dependencies

Capabilities are not independent — some are **foundational** (everything rests on them) and others are **derived** (they only make sense once their prerequisites exist). Mapping this is what produces a sound build order (§5) and prevents architecturally inverted sequencing.

### Foundational capabilities (the bedrock — everything depends on these)

1. **Establish Identity** — nothing happens without an actor.
2. **Hold Roles & Govern Access** — every other capability is gated by "who may do this, where." This is the RBAC substrate.
3. **Manage Profile** — the minimum identity context that downstream matching, participation, and reputation require.

These three are **Tier 0**. No capability outside the Identity domain can be exercised before them.

### Dependency layers

```
Tier 0  Identity:  Establish Identity → Hold Roles / Govern Access → Manage Profile
            │
Tier 1  Community: Operate a Community → Manage Membership → Operate Club / Operate Teams
            │            (depends on Identity + Roles)
            │
Tier 2  Activity:  Run an Event → Manage Participation → Participate
            │            (depends on Community for hosting + Roles)
            │
Tier 2  Commerce:  Collect Payment ← required-by → Manage Participation (paid events)
            │       Manage Refunds, Manage Dues, Settle & Pay Out
            │            (Commerce is depended-upon by Activity/Competition/Venue/Club)
            │
Tier 3  Competition: Run a Tournament → Generate Structure → Schedule Fixtures →
            │         Record Results & Progression
            │            (depends on Community, Teams, Venue, Officiating, Commerce)
            │
Tier 3  Venue:     Operate a Venue → Manage Bookings ← depended-upon by Activity & Competition
            │
Tier 3  Officiating: Offer Assignments / Officiate ← depended-upon by Competition
            │
Tier 1+ Communication: Converse in Context — depends on the existence of its parent object
            │           (Community/Event/Team/Tournament)
            │
Tier 1+ Notifications: Deliver Notifications — depends on Domain Events from any operational capability
            │
Tier 2+ Discovery & Reputation — depend on a populated network (Communities, Events, participation history)
            │
Tier 4  AI / EOS — depends on the published event stream + read models of ALL of the above
```

### Key dependency observations

- **Commerce is a cross-cutting prerequisite, not a sibling.** Paid Participation, paid Tournament Entry, paid Booking, and Dues all depend on **Collect Payment**. Commerce must exist (at least in basic form) before any monetized capability is complete. The Registration↔Payment seam from the Domain Model is the canonical example.
- **Competition is the most dependency-heavy capability** — it sits atop Community (entrants), Teams, Venue (fixtures need slots), Officiating (fixtures need officials), and Commerce (entry fees). This is why it is genuinely hard and why it is core.
- **Communication and Notifications are "shadow" capabilities** — each attaches to a parent operational object and to the event stream respectively. They depend on others but are depended-upon by almost nothing, which makes them safely addable in parallel.
- **Discovery, Reputation, Analytics, and AI are all downstream consumers of the event stream.** They depend on a populated platform and add no new core invariants — consistent with the Domain Model's "downstream consumer" framing. Critically, **nothing core depends on them**, so they can evolve (or be replaced) freely. AI sits at the very top: it depends on everything and is depended-upon by nothing in the core.

> **Sequencing rule that falls out of this:** Build bottom-up. Identity → Community → Activity (+ basic Commerce) before Competition; Venue/Officiating before competitive scheduling; the consumer layer (Discovery, Reputation, Analytics, AI) last and incrementally, because it rests on a working, event-emitting core.

---

## 5. Capability Maturity Roadmap

Capabilities are classified into four maturity bands. Each band is justified by **dependency readiness** (from §4) and **value delivered**. A capability appears in the earliest band where it is both _possible_ (its dependencies exist) and _valuable_.

### MVP — "An organizer can run a paid event end to end, and a player can join it."

The smallest set that delivers the core promise: replace the fragmented stack for the keystone persona (Organizer) and the demand side (Player).

- **Identity:** Establish Identity; Manage Profile; Hold Roles & Govern Access (basic, scoped).
- **Community:** Operate a Community; Manage Membership; Operate Teams (basic).
- **Activity:** Run an Event; Manage Participation (capacity + waitlist); Participate.
- **Commerce:** Collect Payment; Manage Refunds (basic); View Financial Records.
- **Communication:** Converse in Context; Broadcast Announcements.
- **Notifications:** Deliver Notifications (transactional/lifecycle); Manage Notification Preferences (basic).
- **Discovery:** Search the Public Surface (basic).

**Why these and only these:** This is the shortest path to the PRD's north-star — _activated, recurring sporting activity_. It proves the connected-toolset value (the whole loop in one place) without the heaviest capability (Competition) or the consumer layer. Commerce is in MVP because "run a _paid_ event" is the differentiator over free tools; an unpaid MVP would not test the real value or the real hard part (money correctness).

### Growth — "Communities deepen, competition arrives, the network starts to compound."

Capabilities that increase engagement, unlock the competitive core, and begin network effects.

- **Competition:** Run a Tournament; Generate Structure; Schedule Fixtures; Record Results & Progression; Enter Competition.
- **Venue:** Operate a Venue; Manage Bookings; Book a Venue.
- **Officiating:** Offer & Manage Assignments; Officiate.
- **Community:** Operate a Club; Manage Recurring Dues.
- **Commerce:** Manage Recurring Dues; Settle & Pay Out.
- **Discovery & Reputation:** Receive Discovery & Recommendations; Carry Reputation.
- **Analytics:** View Operational Analytics; View Competition Analytics.
- **AI (entry rung):** Use the Assistant (Answer rung — see §6).

**Why now:** Competition and Venue/Officiating are introduced together because Competition _depends_ on them (§4). Reputation and Discovery become valuable only once there's a populated network from MVP usage. The Assistant enters at its lowest, safest autonomy rung once there's real data to answer questions about.

### Scale — "The platform serves many large communities reliably and intelligently."

Capabilities that matter at volume — depth, optimization, and the middle rungs of AI autonomy.

- **Competition:** Constraint-aware automated Scheduling (venues, officials, rest); seeding; multi-venue/multi-day logistics.
- **Venue:** Venue marketplace & discovery; recurring/block bookings; yield/dynamic pricing.
- **Commerce:** Revenue splits between parties; multi-currency; richer financial reporting.
- **Notifications:** AI-prioritized notification feed; smart timing/digesting.
- **Discovery:** Semantic / natural-language search; saved searches & alerts.
- **Reputation:** Verified/sophisticated Skill Rating; cross-context reputation portability.
- **Analytics:** Predictive & benchmarking analytics.
- **AI (middle rung):** Receive Operational Intelligence (churn, under-subscription, optimization); Delegate Actions — **Draft** rung (AI drafts, human approves).

**Why now:** These require both scale (to be worth the complexity) and the operational data accumulated over Growth. AI moves to the Draft rung only after the Answer rung has proven trustworthy and there is enough history to ground good drafts.

### EOS — "The Enterprise Operating System for Sports: supervised autonomy."

The long-term vision capabilities — where AI climbs to supervised action and the platform begins to _run_ operations.

- **AI / EOS:** Delegate Actions — **Supervised Action** rung (AI executes routine coordination under human oversight): automated rescheduling around rainouts, payment chasing, official assignment, communication handling, demand forecasting feeding proactive operations.
- **Cross-domain orchestration:** AI reasoning across the full operational state (the autonomous EOS of the Domain Model's "Stage 3").
- **New downstream contexts** unlocked at this maturity: Sponsorship & Monetization, Marketplace, first-class Trust & Safety automation, Live Experience/Media (explicitly post-V1).

**Why last:** Supervised autonomy is high-stakes and must be _earned_ — it requires the full event stream, mature read-models, proven Answer/Draft trust, and strong guardrails. Per the Domain Model, every AI action remains bound by the same invariants and RBAC as a human action; reaching this band is a matter of raised trust and oversight policy, not loosened domain rules.

> **Roadmap principle:** No capability is scheduled before its dependencies (§4) and its supporting data exist. AI autonomy advances one rung per maturity band — never skipping — so trust compounds alongside capability.

---

## 6. AI Capability Overlay

For every major capability, the AI / EOS context can engage at one of three rungs of the **autonomy ladder** (from the Domain Model). The ladder is strict: a capability earns the next rung only after the prior rung is trusted, and **AI at every rung is bound by the same invariants and RBAC as the equivalent human action** — it can never bypass a domain rule (Domain Model §9, rule 39).

- **Rung 1 — Answer:** AI reads and explains. Grounded Q&A over the actor's own scope. No state change. (Available earliest.)
- **Rung 2 — Draft:** AI proposes a concrete action for human approval. Generates the artifact (a schedule, a message, a refund) but a human commits it.
- **Rung 3 — Supervised Action:** AI executes routine actions automatically, with human oversight, audit, and the ability to intervene/override. (EOS band.)

| Capability | Answer (1) | Draft (2) | Supervised Action (3) |
|---|---|---|---|
| **Operate a Community** | "How healthy is my community? Who's inactive?" | Draft member re-engagement outreach; suggest config changes | Auto-run retention nudges within policy |
| **Manage Membership** | "Who's at risk of lapsing?" | Draft invitations / approvals batch | Auto-approve low-risk requests per rules; auto-flag overdue |
| **Run an Event** | "Is this event likely to fill? What's a good price?" | Draft the event (time/price/capacity) from history | Auto-open recurring events; auto-adjust within policy |
| **Manage Participation** | "What's my waitlist outlook?" | Draft waitlist promotions / reminder sends | Auto-promote waitlist; auto-chase unpaid registrations |
| **Run a Tournament** | "Which format suits these entrants?" | Draft tournament setup from constraints | Auto-progress rounds as results land |
| **Schedule Fixtures** | "Where are my scheduling conflicts?" | Draft a conflict-free schedule (venues/officials/rest) | Auto-reschedule around rainouts/cancellations |
| **Record Results & Progression** | "What do current standings imply?" | Draft standings/next-round from submitted results | Auto-update standings & schedule next round on result |
| **Manage Bookings** (Venue) | "What's my utilization and demand?" | Draft availability/pricing to fill gaps | Auto-accept matching requests; dynamic pricing in policy |
| **Offer Assignments** (Officiating) | "Who's available and well-matched?" | Draft official assignments | Auto-assign best-fit official within rules |
| **Collect Payment / Refunds** | "What's outstanding? Who hasn't paid?" | Draft reminders / policy-based refunds | Auto-send dues/payment reminders; auto-refund on cancel per policy |
| **Converse / Announce** | "Summarize this channel; what needs a reply?" | Draft announcements and replies | Auto-answer routine FAQs in channel; auto-send reminders |
| **Deliver Notifications** | — | Draft digest content & timing | Prioritize, bundle, and time-optimize delivery |
| **Search / Discovery** | Natural-language search; "find me a game at my level" | Draft a shortlist of communities/events/players | Proactively surface & personalize the feed |
| **Carry Reputation** | "How is my reliability trending?" | — (signals are derived, not drafted) | Continuously maintain reputation/skill from events |
| **Operational Analytics** | "Why did revenue dip last month?" | Draft an action plan from the insight | Continuously raise insights & trigger drafted responses |
| **Trust & Safety** (Admin) | "Surface anomalies/abuse signals" | Draft moderation actions for operator review | Auto-flag/quarantine within strict policy + audit |

> **Overlay principles:**
> - **AI is always a consumer/orchestrator, never an owner of invariants** (Domain Model §7). At Rung 3 it issues intent through the capability's own contract, under RBAC — exactly as a human would.
> - **Some capabilities never reach Rung 2/3 for safety** (e.g., reputation is _derived_, not _drafted_; certain financial/safety actions stay human-committed longer by policy).
> - **Removing the AI overlay entirely leaves every capability fully usable by humans.** This is the modular-and-replaceable guarantee.

---

## 7. RBAC Foundations

This section establishes capabilities as the **units of authorization** that the future RBAC design will build on. It deliberately stops short of defining technical roles, permission tables, or policy syntax — those belong in `architecture.md`. Here we define the _conceptual permission model_ that RBAC must implement.

### Capabilities are permission units

Each **leaf (sub-)capability** in §2 is a **permission unit** — an atomic, grantable ability. Authorization is the question: *"May this actor exercise this permission unit, in this scope?"* Because capabilities are stable (unlike features), permission units anchored to them remain valid across redesigns.

### The three coordinates of every authorization decision

An authorization decision is always a function of three things — never just one:

1. **Capability (the ability)** — e.g., *Run an Event*, *Settle & Pay Out*, *Schedule Fixtures*.
2. **Scope (the boundary)** — the specific Community, Club, Team, Tournament, Venue, or the Platform. The same capability granted in different scopes is a different grant. *Organizer of Community A* may *Run an Event* in A and nowhere else.
3. **Role (the carrier of grants)** — a named bundle of capabilities granted to an actor **within a scope**. Roles are how grants are assigned in practice (a User holds Role X in Scope Y, which confers a set of permission units).

> This **(Capability × Scope × Role)** triad is the conceptual contract for RBAC. The Domain Model's invariant — *"an action is permitted only if the acting User holds a Role granting it in the relevant scope"* (§9, rule 3) — is precisely this triad. Scope-awareness is non-negotiable: a platform of thousands of independent communities cannot use global roles.

### Principles the RBAC design must honor

- **Least privilege.** A persona's Core capabilities define its default grants; Optional capabilities are grantable; Restricted capabilities are explicitly withheld (§3 is the source for these defaults).
- **Scope isolation.** Grants never leak across scope boundaries. Being an Organizer somewhere confers nothing elsewhere.
- **Separation of duties.** Some capabilities should not co-reside in one actor for the same transaction (e.g., a Platform Admin acting as participant for personal benefit; an actor approving their own payout dispute). The model must be able to express such exclusions.
- **Delegation.** Roles within a scope can grant lower roles within the same scope (a Club Admin appoints a Coach; an Organizer grants a co-organizer) — but only capabilities they themselves hold, and only within their scope.
- **AI as a constrained principal.** When the AI context acts (Rung 2/3), it acts **as** a principal subject to the identical triad — it is granted capabilities in scopes like any actor and can hold no capability a human in that scope could not. There is no AI bypass.
- **Auditability.** Every exercise of a sensitive permission unit (money, access changes, trust & safety, AI supervised actions) is attributable and recorded — the basis for the audit trail.

### What is intentionally deferred

Concrete role definitions, the permission-grant data model, policy evaluation, token/claim design, and enforcement mechanics are **out of scope here** and belong to the architecture phase. This section only guarantees that those designs will have a **stable, capability-anchored, scope-aware vocabulary** to build on.

---

## 8. Future Evolution

The capability map is built to **grow by addition, not disruption** — mirroring the Domain Model's "extension over mutation" discipline. The mechanisms:

### New capabilities slot into existing domains

Most future abilities are new **sub-capabilities under an existing Capability Domain**. "Dynamic venue pricing," "tournament seeding," "membership tiers" are leaves added under *Manage Bookings*, *Run a Tournament*, *Manage Membership* — the domain, its boundary, and its existing permission units are untouched. New leaves become new permission units (§7) granted to existing Roles without redefining them.

### Genuinely new domains are added as downstream consumers

When a capability has no home in an existing domain, it arrives as a **new Capability Domain backed by a new (usually downstream) Bounded Context** — consuming the published event stream, adding **no new core invariants**, and depended-upon by nothing in the core. From the Domain Model's evolution section, the likely additions:

- **Sponsorship & Monetization** — community subscriptions, sponsorships, revenue splits.
- **Marketplace** — venue marketplace, equipment, services.
- **Trust & Safety (first-class)** — automated abuse/fraud detection at scale.
- **Live Experience / Media** — spectating, streaming (explicit post-V1).

Each plugs into the event backbone and the (Capability × Scope × Role) authorization model already in place — so onboarding a new domain requires no change to existing capabilities or grants.

### AI deepens within its own domain

Advancing AI from Answer → Draft → Supervised Action is evolution **within the AI / EOS domain's authority and policy** — new rungs on existing capabilities, not changes to the capabilities themselves. Because AI is a constrained principal under the same RBAC triad, raising autonomy is a trust-and-policy change, never a capability-model change.

### Generic domains evolve behind their boundaries

Commerce and Identity wrap generic providers behind anti-corruption boundaries. Swapping a payment provider, adding settlement models, or adopting new identity standards changes the _inside_ of those domains' capabilities, not their capability surface or the grants others hold against them.

### The disciplines that keep this true

1. **Capabilities stay capability-shaped** — phrased as durable business abilities in the Ubiquitous Language, never as features. New value is a new capability or sub-capability, never a feature smuggled into the map.
2. **Domains stay aligned to Bounded Contexts** — so a new capability lands in the context that owns its meaning, preserving boundary integrity.
3. **Authorization stays capability-anchored and scope-aware** — every new permission unit is just another leaf in the (Capability × Scope × Role) model, so RBAC absorbs growth without redesign.
4. **The consumer layer stays downstream** — Discovery, Reputation, Analytics, and AI consume; they never become prerequisites of the core, so they can change freely.

> In five years SportsOS may possess capabilities not listed here — but *Run an Event*, *Run a Tournament*, and *Collect Payment* will still mean what they mean today, still trace to the same contexts, and still be granted through the same scope-aware model. The map grows outward from a stable core.

---

_End of Capability Map v1.0. This document defines the functional capability model only. It guides — and must remain consistent with — the Domain Model (`domain-model.md`) and Product Requirements (`prd.md`), and feeds the forthcoming architecture and authorization design (`architecture.md`). It specifies no APIs, data structures, or implementation._
