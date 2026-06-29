# SportsOS — Event Storming

**Status:** Draft v1.0
**Phase:** Milestone 0 — Architecture & Product Definition
**Owner:** Architecture
**Last updated:** 2026-06-29

> This document captures **how the SportsOS business behaves over time** using Event Storming. It models the flow of commands, domain events, policies, and processes that move the business forward — the temporal, behavioural complement to the structural `domain-model.md`.
>
> It contains **no database schemas, no API contracts, and no implementation**. Events here are _business facts_, not message payloads; commands are _intentions_, not endpoints; read models are _decision-support views_, not tables or queries. The "shape" of any of these is an architecture-phase concern.
>
> Source documents: `prd.md`, `domain-model.md`, `capability-map.md`. The domain events catalogued here are consistent with Domain Model §6; the AI rungs referenced here are the autonomy ladder of Capability Map §6.

---

## 1. Purpose

### Why Event Storming

Structural modelling (the Domain Model) tells us _what exists_ — entities, aggregates, contexts, invariants. It does not, on its own, tell us _what happens_. Event Storming fills that gap: it reconstructs the business as a **timeline of facts** — "something happened," then "because of it, something else happened" — and surfaces the commands that trigger those facts, the rules that constrain them, the policies that react to them, and the long-running processes that stitch them together.

This matters for SportsOS for three reasons:

1. **It reveals the real workflows.** Community sport is a sequence of events in time — a community forms, an event is published, players register and pay, fixtures are scheduled, results come in, money settles. Modelling the _flow_ exposes the seams, the race conditions, and the failure paths that a static model hides.

2. **It is the bridge to architecture.** Domain events are the integration backbone of the system (Domain Model §8). Event Storming is how we discover and name that backbone _before_ we design services around it — so the architecture follows the business behaviour, not the reverse.

3. **It is the substrate for intelligence.** The EOS/AI vision depends entirely on a faithful, well-named stream of business facts to observe and reason over. Event Storming defines that stream as a first-class deliverable, so the intelligence layer is designed _into_ the platform rather than retrofitted.

### Why SportsOS is fundamentally event-driven

SportsOS is event-driven not as a technology choice but because **the business itself is a stream of events**. Three properties make this intrinsic:

- **The operational reality is temporal and reactive.** Nothing in community sport is a static record — it is a chain of reactions. A payment succeeding _causes_ a registration to confirm, which _causes_ a waitlist to shrink, which _causes_ a notification, which _causes_ a player to show up. The business is literally "this happened, so that happened."

- **The contexts are autonomous and must stay decoupled.** The Domain Model deliberately splits the platform into many bounded contexts that coordinate through events, not through shared state. The only way Activity, Competition, Venue, Payments, Notifications, Reputation, and AI can collaborate without becoming a tangled monolith is by **publishing and reacting to facts**.

- **The intelligence layer is a pure observer.** The EOS vision requires a context that watches everything and progressively automates it — without owning any core invariant. That is only possible if "everything that matters" is emitted as an observable event. An event-driven core is the precondition for an autonomous EOS.

> In short: we are not choosing to make SportsOS event-driven. We are recognising that **community sport is already an event stream**, and modelling it honestly.

---

## 2. Event Storming Method

A brief shared notation. (Colours are the conventional Event Storming sticky-note colours, given for reference; this document is text, so each element is labelled explicitly.)

| Element | Convention | Meaning in SportsOS |
|---|---|---|
| **Domain Event** *(orange)* | Past-tense fact | Something meaningful that **happened** in the business and cannot be un-happened. The atoms of the timeline. e.g., `RegistrationConfirmed`. Expressed in the Ubiquitous Language. |
| **Command** *(blue)* | Imperative intention | An actor's **request to change something** — an intention that may be accepted or rejected. e.g., `RegisterForEvent`. A command, if accepted and valid, produces one or more Domain Events. |
| **Actor** *(yellow)* | The initiator | The **role-in-scope** issuing a command — Player, Organizer, Coach, Venue Owner, Official, Platform Admin, or the **EOS/AI** acting as a constrained principal. |
| **Policy** *(lilac/purple)* | "Whenever X, then Y" | A **reactive rule**: when a Domain Event occurs, automatically issue a follow-on command (possibly into another context). The connective tissue of workflows. e.g., *Whenever `PaymentSucceeded`, then `ConfirmRegistration`.* |
| **Business Rule / Invariant** *(yellow, small)* | Constraint on a command | The conditions under which a command is **accepted or rejected**. Maps to Domain Model §9 invariants. e.g., "confirmed registrations ≤ capacity." |
| **External System** *(pink)* | Outside the boundary | A system **we integrate but do not own** — payment processor, email/SMS/push delivery, etc. Wrapped behind anti-corruption boundaries. |
| **Read Model** *(green)* | Decision-support view | A **purpose-built view of state** that an actor or policy reads to decide. Not a table — a conceptual projection. e.g., "Organizer Dashboard," "Venue Availability View." |
| **Aggregate** *(implicit)* | Consistency owner | The Domain Model aggregate that **decides** whether a command is valid and **emits** the resulting events (Domain Model §5). |

**Reading a flow:** `Actor → issues Command → (Aggregate checks Business Rules) → emits Domain Event(s) → Policy reacts → issues next Command …`, while **Read Models** are updated from events and **EOS** observes the event stream throughout.

---

## 3. Major Business Flows

Each flow below is modelled with: **Actor**, **Command(s)**, **Business Rules**, **Domain Events**, **Policies**, **External Systems**, **Read Models**, and **Future AI (EOS) Observation Points**. Events use the catalogue from Domain Model §6.

> Convention: `Command` is imperative; `EventEmitted` is past-tense; *Whenever … then …* denotes a Policy.

### 3.1 User Registration

- **Actor:** Prospective User (self).
- **Commands:** `RegisterUser`, `VerifyContact`, `SelectRoles`, `CompleteProfile`.
- **Business Rules:** Identity is unique (no duplicate accounts by design); money/trust-bearing actions require a verified User (DM §9.1–2).
- **Domain Events:** `UserRegistered` → `UserVerified` → `RoleGranted` (per selected role) → `ProfileCompleted`.
- **Policies:** *Whenever `UserRegistered`, then issue contact verification.* *Whenever `UserVerified`, then enable role-appropriate onboarding.* *Whenever `ProfileCompleted`, then request initial recommendations.*
- **External Systems:** Email/SMS delivery (verification); Identity provider (if SSO, future).
- **Read Models:** User Profile View; Onboarding Progress View.
- **EOS Observation Points:** Profile signals (sport, level, location) seed the recommendation model; verification funnel drop-off feeds activation analytics.

### 3.2 Community Creation

- **Actor:** Organizer.
- **Commands:** `CreateCommunity`, `ConfigureCommunity` (visibility, membership model, rules).
- **Business Rules:** Only a verified User may create; creator becomes Organizer of that scope (DM §9.3–4); a private community is invite/request-only (DM §9.9).
- **Domain Events:** `CommunityCreated` → `CommunityConfigured` → `ChannelCreated` (its conversation space).
- **Policies:** *Whenever `CommunityCreated`, then create its default Channel.* *Whenever `CommunityCreated`, then index it for Discovery (if discoverable).* *Whenever `CommunityCreated`, then grant the creator the Organizer Role in that scope.*
- **External Systems:** None (Search indexing is internal Discovery context).
- **Read Models:** Community Profile View; Community Directory (Discovery); Organizer's Communities View.
- **EOS Observation Points:** New community attributes feed player↔community matching; community formation rate feeds growth analytics.

### 3.3 Joining Communities

- **Actor:** Player (joiner); Organizer (approver) for request/invite models.
- **Commands:** `RequestMembership` / `AcceptInvitation`, `ApproveMembership`, `DeclineMembership`.
- **Business Rules:** At most one active Membership per User per Community (DM §9.5); private communities require invite/accepted request (DM §9.9); membership lifecycle transitions valid (DM §9.6).
- **Domain Events:** `MembershipRequested` / `MembershipInvited` → `MembershipActivated` (a.k.a. `PlayerJoinedCommunity`) → (or `MembershipDeclined`).
- **Policies:** *Whenever `MembershipRequested` (request model), then notify Organizer to review.* *Whenever `MembershipActivated`, then add to Community Channel & member directory.* *Whenever `MembershipActivated`, then refresh the member's recommendations.*
- **External Systems:** None.
- **Read Models:** Member Directory; Pending Requests View (Organizer); My Communities View (Player).
- **EOS Observation Points:** Join/decline patterns refine matching; request approval latency is an organizer-experience signal.

### 3.4 Event Creation

- **Actor:** Organizer.
- **Commands:** `DraftEvent` (time, Venue intent, capacity, Skill Level, pricing, cancellation policy).
- **Business Rules:** Actor holds organizing Role in the Community scope (DM §9.4); capacity and pricing well-formed; cancellation policy attached.
- **Domain Events:** `EventDrafted`.
- **Policies:** *Whenever `EventDrafted` with a Venue intent, then request a tentative Booking (see 3.7).*
- **External Systems:** None at draft stage.
- **Read Models:** Draft Event View; Organizer's Events View.
- **EOS Observation Points:** Draft parameters vs. historical fill outcomes → "is this likely to fill / is the price right" (Answer/Draft rungs).

### 3.5 Event Publishing

- **Actor:** Organizer.
- **Commands:** `PublishEvent`, `OpenRegistration`.
- **Business Rules:** Only an Organizer of the scope may publish (DM §9.4); event must be valid/complete; a Venue Booking should be secured (or explicitly venue-less) before going live.
- **Domain Events:** `EventPublished` → `EventRegistrationOpened`.
- **Policies:** *Whenever `EventPublished`, then index for Discovery & notify matched players.* *Whenever `EventRegistrationOpened`, then announce in the Community Channel.*
- **External Systems:** Notification delivery (downstream).
- **Read Models:** Public Event Listing (Discovery); Community Feed; Organizer Event Dashboard.
- **EOS Observation Points:** Publish→first-registration latency; match-quality of notified players (recommendation effectiveness).

### 3.6 Event Registration

- **Actor:** Player (or Team captain for team events).
- **Commands:** `RegisterForEvent`, `WithdrawRegistration`.
- **Business Rules:** No duplicate active Registration (DM §9.10); confirmed ≤ capacity (DM §9.11); registration only while Registration Open (DM §9.16); paid events confirm only after payment (DM §9.12); waitlist promotion is order-preserving (DM §9.13).
- **Domain Events:** `PlayerRegistered` (Pending) → [if paid: payment saga, 3.10] → `RegistrationConfirmed`; or `PlayerWaitlisted`; or `EventReachedCapacity`; `RegistrationWithdrawn`.
- **Policies:** *Whenever `PlayerRegistered` for a paid event, then initiate Payment (start Registration+Payment saga).* *Whenever `PaymentSucceeded` (for this cause), then `ConfirmRegistration`.* *Whenever `RegistrationWithdrawn` and a Waitlist exists, then `PromoteWaitlist`.* *Whenever `EventReachedCapacity`, then close registration / route to Waitlist.*
- **External Systems:** Payment processor (via Payments context, 3.10).
- **Read Models:** Event Roster & Waitlist View; My Registrations View; Capacity/Fill View (Organizer).
- **EOS Observation Points:** Fill velocity → under-subscription risk (Operational Intelligence); unpaid-pending aging → "chase unpaid" draft action; waitlist dynamics → demand signal.

### 3.7 Venue Booking

- **Actor:** Organizer (booking party); Venue Owner (supplier).
- **Commands:** `RequestBooking`, `ConfirmBooking`, `CancelBooking`.
- **Business Rules:** No two confirmed Bookings overlap a Time Slot (DM §9.24); booking only against published availability (DM §9.25); cancellation applies venue policy (DM §9.26).
- **Domain Events:** `BookingRequested` → `VenueBooked` (confirmed) → (`BookingCancelled`) → `BookingCompleted`.
- **Policies:** *Whenever `BookingRequested` (instant-book venue), then auto-confirm if slot free.* *Whenever `VenueBooked`, then mark the Event/Fixture scheduled.* *Whenever `BookingCancelled`, then free the slot and trigger refund per policy (3.11).* *Whenever `BookingConfirmed` and payment required, then initiate booking Payment.*
- **External Systems:** Payment processor (booking payment).
- **Read Models:** Venue Availability View; Venue Bookings Calendar; Organizer's Venue Holds.
- **EOS Observation Points:** Utilization gaps → fill suggestions (Venue Owner); demand-vs-supply mismatch → marketplace signal; conflict-rate → scheduling-quality signal.

### 3.8 Tournament Lifecycle

- **Actor:** Organizer (run); Teams/Players (entry).
- **Commands:** `CreateTournament`, `OpenEntry`, `EnterTournament`, `CloseEntry`, `GenerateBracket`, `ScheduleFixtures`, `StartTournament`, `ConcludeTournament`.
- **Business Rules:** Cannot start without a valid Bracket/schedule (DM §9.17); entry frozen after close (DM §9.18); a side not double-booked in time (DM §9.19); tournament completes only when all required fixtures complete (DM §9.22); standings derived from results only (DM §9.21).
- **Domain Events:** `TournamentCreated` → `TournamentEntryOpened` → `TeamEnteredTournament`* → `TournamentEntryClosed` → `BracketGenerated` → `FixturesScheduled` → `TournamentStarted` → (match lifecycle 3.9 per fixture) → `RoundCompleted`* → `TournamentCompleted` → `TournamentSettled`.
- **Policies:** *Whenever `TournamentEntryClosed`, then `GenerateBracket`.* *Whenever `BracketGenerated`, then `ScheduleFixtures` (request Bookings + Assignments).* *Whenever `RoundCompleted`, then schedule the next round.* *Whenever `EnterTournament` for paid entry, then initiate entry Payment.*
- **External Systems:** Payment processor (entry fees).
- **Read Models:** Tournament Overview; Bracket/Standings View; Fixture Schedule; Entrants List.
- **EOS Observation Points:** Format-vs-entrants fit → setup recommendation; scheduling constraints → conflict-free draft schedule (Draft rung) → auto-reschedule on rainout (Supervised, EOS band).

### 3.9 Match (Fixture) Lifecycle

- **Actor:** Organizer/Coach (schedule); Official (officiate); whoever is authorized (record result).
- **Commands:** `ScheduleFixture`, `RescheduleFixture`, `AssignOfficial`, `StartFixture`, `RecordResult`, `CompleteFixture`, `ForfeitFixture`.
- **Business Rules:** Reschedule must not create venue/official conflict (DM §9.23); cannot complete without a recorded Result (DM §9.20); official not double-assigned (DM §9.27); fulfilment requires prior acceptance (DM §9.28).
- **Domain Events:** `FixtureScheduled` → `OfficialAssignmentOffered` → `AssignmentAccepted` → `FixtureStarted` → `ResultRecorded` → `FixtureCompleted` (→ `StandingsUpdated`); or `FixtureForfeited`; `FixtureRescheduled`.
- **Policies:** *Whenever `FixtureScheduled`, then offer Official Assignment (3.* officiating).* *Whenever `ResultRecorded`, then `UpdateStandings` and check round completion.* *Whenever `FixtureRescheduled`, then revalidate Bookings & Assignments.*
- **External Systems:** Notification delivery (fixture reminders).
- **Read Models:** Fixture Detail; Live Standings; Official's Assignments View.
- **EOS Observation Points:** Result patterns → standings/next-round draft; reschedule frequency → reliability signal; official acceptance latency → assignment-matching improvement.

### 3.10 Payment Lifecycle

- **Actor:** Payer (Player/Team/booking party); the originating context (cause).
- **Commands:** `InitiatePayment`, `AuthorizePayment`, `CapturePayment`, `ConfirmPayment`.
- **Business Rules:** Every payment has exactly one cause (DM §9.29); no double-charge per cause / idempotent (DM §9.31); amount immutable once succeeded (DM §9.30); single currency per payment (DM §9.32).
- **Domain Events:** `PaymentInitiated` → `PaymentAuthorized` → `PaymentSucceeded` (or `PaymentFailed`).
- **Policies:** *Whenever `PaymentSucceeded`, then notify the originating cause to advance (e.g., `ConfirmRegistration`, confirm Booking, confirm Entry).* *Whenever `PaymentFailed`, then notify the cause to release the hold (compensation — see saga §5).*
- **External Systems:** **Payment processor** (the only true money-movement system; wrapped behind an anti-corruption boundary — Domain Model §8).
- **Read Models:** Payment Status View; Outstanding vs. Paid (Organizer/Venue); Receipts (payer).
- **EOS Observation Points:** Failure/abandon rates → checkout-friction insight; outstanding aging → automated reminder draft; payment timing → cash-flow forecasting (EOS band).

### 3.11 Refund Lifecycle

- **Actor:** Organizer/Venue Owner/Platform Admin (initiator); system (policy-driven).
- **Commands:** `RequestRefund`, `ApproveRefund`, `IssueRefund`.
- **Business Rules:** Refund honours the cancellation policy (DM §9.15, §9.26); refund obligations must be settled before the cause is considered Settled (DM §9.34); a refund is itself a recorded event, never a silent amount change (DM §9.30).
- **Domain Events:** `RefundRequested` → `RefundApproved` → `PaymentRefunded` (full/partial).
- **Policies:** *Whenever `EventCancelled` or `BookingCancelled`, then compute & issue refunds per policy.* *Whenever `PaymentRefunded`, then update the cause's financial state and notify the payer.* *Whenever refunds outstanding, then block Settlement of the cause.*
- **External Systems:** Payment processor (refund execution).
- **Read Models:** Refund Status View; Outstanding Refund Obligations (blocks settlement).
- **EOS Observation Points:** Refund-rate by event type/organizer → quality/risk signal; policy-driven refund automation (Supervised, within policy).

### 3.12 Team Management

- **Actor:** Coach / Captain / Club Admin.
- **Commands:** `FormTeam`, `AddPlayerToRoster`, `RemovePlayerFromRoster`, `AppointCaptain`, `SetLineup` (future), `DisbandTeam`.
- **Business Rules:** A Player appears at most once on a roster (DM §9.7); exactly one Captain at a time (DM §9.8).
- **Domain Events:** `TeamFormed` → `PlayerAddedToRoster`* / `PlayerRemovedFromRoster` / `CaptainAppointed` → (`TeamDisbanded`).
- **Policies:** *Whenever `PlayerAddedToRoster`, then add to Team Channel & notify.* *Whenever `TeamFormed` within a Club, then link to the Club.*
- **External Systems:** None.
- **Read Models:** Team Roster View; Player's Teams View; Club Teams Overview.
- **EOS Observation Points:** Roster stability/availability → lineup suggestions (future); roster gaps → recruit recommendations.

### 3.13 Messaging

- **Actor:** Any Member of the parent object (Community/Event/Team/Tournament); Organizer (announcements).
- **Commands:** `PostMessage`, `PostAnnouncement`, `SendDirectMessage`, `ModerateMessage`.
- **Business Rules:** A User may post only in Channels of objects they belong to (DM §9.35); moderation requires scope authority.
- **Domain Events:** `MessagePosted`, `AnnouncementPosted`, `MessageRemoved`.
- **Policies:** *Whenever `AnnouncementPosted`, then fan out Notifications per preferences.* *Whenever `MessagePosted` flagged, then route to Moderation (3.16).*
- **External Systems:** Real-time delivery; Notification delivery.
- **Read Models:** Channel Conversation View; Unread/Mentions View.
- **EOS Observation Points:** Thread content → summarization & draft replies (Answer/Draft); recurring questions → FAQ auto-answer (Supervised); sentiment → community-health signal.

### 3.14 Notifications

- **Actor:** System (policy-driven), reacting to Domain Events; User (manages preferences).
- **Commands:** `RequestNotification`, `UpdateNotificationPreferences`.
- **Business Rules:** Respect per-category/per-channel preferences; essential transactional/legal notices always delivered (DM §9.36).
- **Domain Events:** `NotificationRequested` → `NotificationDelivered` (delivery is an infrastructural fact surfaced for analytics).
- **Policies:** *Whenever <any significant Domain Event>, then evaluate notification rules and, if opted-in, `RequestNotification`.* (Notifications is the canonical multi-event subscriber — see §4.)
- **External Systems:** Email / SMS / Push delivery providers.
- **Read Models:** Notification Inbox; Notification Preferences View.
- **EOS Observation Points:** Engagement by channel/time → smart prioritization & timing (Supervised); over-notification → digest suggestions.

### 3.15 Reputation Updates

- **Actor:** System (derived; reputation is **observed, never authored** — Capability Map §6 carve-out).
- **Commands:** *(none direct)* — reputation responds to events, not commands.
- **Business Rules:** Reputation is derived from recorded facts (participation, no-shows, results, fulfilment); it cannot be set arbitrarily; respects privacy boundaries.
- **Domain Events:** `ReputationSignalRecorded` → `ReputationUpdated`.
- **Policies:** *Whenever `ParticipantCheckedIn` / `ParticipantMarkedNoShow` / `AssignmentFulfilled` / `ResultRecorded`, then `RecordReputationSignal`.* *Whenever signals accumulate, then `UpdateReputation`.*
- **External Systems:** None.
- **Read Models:** Reputation/Reliability View; Skill Rating trend.
- **EOS Observation Points:** Reputation trajectories → reliability-aware matching & risk flags; never a Draft/Action target (derived only).

### 3.16 Moderation

- **Actor:** Member (reporter); Organizer (scope moderation); Platform Admin (platform moderation).
- **Commands:** `ReportContentOrUser`, `ReviewReport`, `TakeModerationAction` (warn/remove/suspend).
- **Business Rules:** Action requires appropriate scope authority; separation of duties (DM §9 / Capability Map §7); actions are audited.
- **Domain Events:** `ContentReported` → `ReportReviewed` → `ModerationActionTaken` (e.g., `MessageRemoved`, `UserSuspended`).
- **Policies:** *Whenever `ContentReported`, then route to the right scope's moderation queue.* *Whenever `ModerationActionTaken`, then notify parties & record audit.*
- **External Systems:** None (detection may use AI — see EOS).
- **Read Models:** Moderation Queue; Case History; Audit Trail.
- **EOS Observation Points:** Anomaly/abuse detection → surface signals (Answer) → draft moderation actions (Draft) → auto-quarantine within strict policy + audit (Supervised); **never bypasses human-committed safety rules** without explicit policy.

### 3.17 Administration

- **Actor:** Platform Admin.
- **Commands:** `GrantPlatformRole`, `SuspendUser`, `ResolveDispute`, `IssueOperatorRefund`, `UpdatePolicy`.
- **Business Rules:** Platform-scope authority required; separation of duties (no acting-as-participant for personal benefit — Capability Map §3.7); all sensitive actions audited (DM §9 / Capability Map §7).
- **Domain Events:** `RoleGranted`/`RoleRevoked` (platform), `UserSuspended`, `DisputeResolved`, `PolicyUpdated`.
- **Policies:** *Whenever `DisputeResolved` with refund, then trigger Refund (3.11).* *Whenever `UserSuspended`, then revoke active sessions & notify.* *Whenever any sensitive admin action, then write audit.*
- **External Systems:** None core (may notify externally).
- **Read Models:** Platform Health Dashboard; Dispute Queue; Audit Trail; Compliance View.
- **EOS Observation Points:** Platform-wide anomaly detection; dispute-pattern insights; **all EOS admin assistance is operator-supervised and audited.**

> **Cross-flow note:** Almost every flow ends by emitting events that **Notifications**, **Discovery**, **Reputation**, **Analytics**, and **EOS** consume. Those five are downstream of the entire timeline (Capability Map §4) — which is exactly what makes the event stream the integration backbone (§4 below).

---

## 4. Cross-Context Events

Some Domain Events are consumed by **many** bounded contexts beyond the one that emitted them. These are the **high-fan-out events** — and they are precisely why the event stream becomes the platform's integration backbone.

| Event | Emitted by | Consumed by | Why |
|---|---|---|---|
| `UserRegistered` / `UserVerified` | Identity | Community, Notifications, Discovery, Reputation, EOS | Establishes the actor everyone references; seeds onboarding, matching, reputation. |
| `MembershipActivated` (`PlayerJoinedCommunity`) | Community | Communication (add to Channel), Notifications, Discovery, Reputation, EOS | Belonging changes who can see/do/converse; drives re-recommendation. |
| `EventPublished` | Activity | Discovery (index), Notifications (notify matches), Communication (announce), EOS | The moment supply meets demand; many contexts must react. |
| `PlayerRegistered` / `RegistrationConfirmed` | Activity | Payments (cause), Notifications, Reputation, Analytics, EOS | The participation fact; ties money, reputation, capacity, and intelligence together. |
| **`PaymentSucceeded`** | Payments | Activity/Competition/Venue (advance the cause), Notifications, Analytics, EOS | **The pivotal cross-context fact** — it unblocks registrations, entries, and bookings across contexts (the core saga seam). |
| `PaymentFailed` / `PaymentRefunded` | Payments | The originating cause (compensation), Notifications, Analytics, EOS | Drives compensation and settlement gating everywhere money flows. |
| `VenueBooked` / `BookingCancelled` | Venue | Activity, Competition (scheduling), Notifications, EOS | Schedules/unschedules events and fixtures across contexts. |
| `ResultRecorded` / `StandingsUpdated` | Competition | Reputation, Notifications, Analytics, EOS | Feeds reputation, standings views, and progression. |
| `FixtureScheduled` | Competition | Venue (booking), Officiating (assignment), Notifications, EOS | Triggers two supplier contexts at once. |
| `EventCancelled` / `TournamentCancelled` | Activity/Competition | Payments (refunds), Communication, Notifications, EOS | Fans out refunds, announcements, and waitlist closure. |

### Why these become the integration backbone

- **They are the only sanctioned coupling between contexts.** Contexts never reach into each other's state; they react to each other's published facts. The set of cross-context events _is_ the contract surface between bounded contexts.
- **They encode the eventual-consistency seams.** Each high-fan-out event (especially `PaymentSucceeded`) marks a point where the system is deliberately eventually consistent across aggregates — the seams the Domain Model called out (§5/§8) are exactly these events.
- **They are the EOS feed.** The intelligence layer subscribes to this same backbone. Designing the cross-context events well now means EOS gets a rich, faithful, well-named stream for free.
- **They are stable.** Internal events may churn as a context evolves; cross-context events are a published language and must evolve compatibly (see Event Contracts §7). Treating them as the backbone forces that discipline.

> **Architectural consequence (for the next phase):** the cross-context event set is the **first thing** the architecture phase should formalise — it determines service boundaries, the messaging substrate, and the EOS observation layer. Internal-only events can be designed later, per context.

---

## 5. Long-Running Business Processes (Sagas)

Some workflows span **multiple contexts and multiple aggregates** and cannot complete in a single consistent step. These are **sagas** (process managers): they listen for events, issue the next command, and — crucially — define **compensation** when a step fails. Because SportsOS spans Payments, Venues, Officials, and core operations, getting the compensation paths right is where correctness lives.

> A saga holds no business invariant of its own; it **coordinates** aggregates that each hold their own invariants, accepting eventual consistency between them.

### 5.1 Registration + Payment Saga  *(the canonical seam)*

- **Trigger:** `PlayerRegistered` for a paid Event (Registration created **Pending**, holding a provisional capacity slot).
- **Happy path:** `InitiatePayment` → `PaymentSucceeded` → *policy:* `ConfirmRegistration` → `RegistrationConfirmed` → notify + receipt.
- **Failure paths & compensation:**
  - `PaymentFailed` / timeout → **compensate:** `ReleaseRegistration` (free the provisional slot) → `RegistrationCancelled` → *if a Waitlist exists,* `PromoteWaitlist`. The freed slot must not be lost.
  - Duplicate-charge risk → guarded by idempotency-per-cause (DM §9.31); the saga is idempotent on the cause identity.
- **Why a saga:** Registration and Payment are **separate aggregates** (DM §5). We never span one transaction across both; the saga reconciles them. This is the seam the whole platform's money correctness rests on.

### 5.2 Tournament Creation & Scheduling Saga

- **Trigger:** `TournamentEntryClosed`.
- **Happy path:** `GenerateBracket` → `BracketGenerated` → `ScheduleFixtures` → *for each fixture:* `RequestBooking` (Venue) **and** `AssignOfficial` (Officiating) → on `VenueBooked` **and** `AssignmentAccepted` → `FixtureScheduled` → when all scheduled → `TournamentStarted`.
- **Failure paths & compensation:**
  - A Venue slot becomes unavailable / `BookingRejected` → **compensate:** re-attempt alternative slot; if none, mark fixture **Unscheduled** and surface to Organizer (do not start the tournament with an invalid schedule — DM §9.17).
  - Official declines and no alternative → fixture flagged **Needs Official**; tournament can start only when the invariant (valid schedule) holds.
  - Partial scheduling → the saga tracks per-fixture readiness; `TournamentStarted` is withheld until the structural invariant is satisfied.
- **Why a saga:** Coordinates **three contexts** (Competition, Venue, Officiating) plus optional Payments (entry fees), each asynchronous, each able to fail independently.

### 5.3 Venue Booking + Payment Saga

- **Trigger:** `BookingRequested` requiring payment.
- **Happy path:** hold slot (tentative) → `InitiatePayment` → `PaymentSucceeded` → `VenueBooked` (confirmed) → notify.
- **Failure paths & compensation:**
  - `PaymentFailed` → **compensate:** `ReleaseSlotHold` → `BookingCancelled`; slot returns to availability (no orphaned hold).
  - Slot taken between request and confirm (race) → reject with conflict; refund any captured amount (invoke Refund saga); offer alternatives.
- **Why a saga:** The Venue's double-booking invariant (DM §9.24) and Payments are separate aggregates/contexts; a tentative hold + confirm-on-payment pattern needs explicit compensation.

### 5.4 Refund Processing Saga

- **Trigger:** `EventCancelled` / `BookingCancelled` / `DisputeResolved` (with refund) / `RegistrationWithdrawn` within policy.
- **Happy path:** compute owed amount per Cancellation Policy → `IssueRefund` → `PaymentRefunded` → update cause financial state → notify → unblock Settlement.
- **Failure paths & compensation:**
  - Refund execution fails at processor → retry with backoff; if unresolved, raise to Platform Admin (operator refund); **cause stays Unsettled** until obligations clear (DM §9.34).
  - Partial-refund policies → multiple `PaymentRefunded` events tracked to completion before Settlement is allowed.
- **Why a saga:** Refunds gate Settlement across Payments and the originating context; outstanding obligations must block payout — a multi-step, multi-aggregate guarantee.

### 5.5 Organizer / Membership Approval Saga

- **Trigger:** `MembershipRequested` (request-model community) or `OfficialAssignmentOffered`.
- **Happy path:** route to approver → `ApproveMembership` / `AssignmentAccepted` → `MembershipActivated` / `AssignmentFulfilled-ready` → onboard (Channel, notifications).
- **Failure paths & compensation:**
  - Decline / timeout/expiry → `MembershipDeclined` / `AssignmentDeclined`; for assignments, **compensate** by offering the next-best Official (loops back into the Scheduling saga 5.2).
  - Approver inaction → escalation/reminder policy; expiry after a window.
- **Why a saga:** Human-in-the-loop, time-bounded, with ret/escalation and a compensation loop back to scheduling.

### 5.6 Settlement / Payout Saga *(end-of-lifecycle)*

- **Trigger:** `EventCompleted` / `TournamentCompleted` / `BookingCompleted`.
- **Happy path:** verify **no outstanding refunds** (DM §9.34) → compute entitled net per payee (organizer/venue/official) → `InitiatePayout` → `PayoutSettled` → mark cause **Settled**.
- **Failure paths & compensation:** payout failure → retry/escalate; never settle while refunds outstanding or disputes open (gate held).
- **Why a saga:** Reconciles all money for a cause across Payments and the operational context, only after the operational lifecycle and refund obligations resolve.

> **Saga design principles (for the architecture phase):** every saga is (1) **idempotent on a correlation identity**, (2) explicit about its **compensation** for each step, (3) holder of **no business invariant** (those stay in aggregates), and (4) **observable** — its progress and failures are themselves events EOS can watch. Compensation favours **releasing holds and restoring availability** so the system never strands capacity, slots, or money.

---

## 6. Event Taxonomy

Events classified by domain (aligning with Domain Model §6 and Capability Map §2). This taxonomy is the organising scheme for the event stream and the EOS observation layer.

### Identity
`UserRegistered`, `UserVerified`, `UserSuspended`, `UserDeactivated`, `RoleGranted`, `RoleRevoked`, `ProfileCompleted`

### Community
`CommunityCreated`, `CommunityConfigured`, `CommunityVisibilityChanged`, `CommunityArchived`, `ClubFounded`, `ClubDissolved`, `TeamFormed`, `PlayerAddedToRoster`, `PlayerRemovedFromRoster`, `CaptainAppointed`, `TeamDisbanded`, `MembershipRequested`, `MembershipInvited`, `MembershipActivated` (`PlayerJoinedCommunity`), `MembershipDeclined`, `MembershipSuspended`, `MembershipLapsed`, `MemberLeftCommunity`, `InvitationIssued`, `InvitationAccepted`, `InvitationDeclined`

### Competition *(includes Activity/Events + Tournaments/Fixtures + Venue + Officiating — the "what happens on the field/court" cluster)*
**Activity:** `EventDrafted`, `EventPublished`, `EventRegistrationOpened`, `EventReachedCapacity`, `EventRegistrationClosed`, `EventStarted`, `EventCompleted`, `EventSettled`, `EventCancelled`, `PlayerRegistered`, `RegistrationConfirmed`, `PlayerWaitlisted`, `WaitlistPromoted`, `RegistrationWithdrawn`, `ParticipantCheckedIn`, `ParticipantMarkedNoShow`
**Tournament/Fixture:** `TournamentCreated`, `TournamentEntryOpened`, `TeamEnteredTournament`, `TournamentEntryClosed`, `BracketGenerated`, `FixturesScheduled`, `FixtureScheduled`, `FixtureRescheduled`, `FixtureStarted`, `ResultRecorded`, `FixtureCompleted`, `FixtureForfeited`, `StandingsUpdated`, `RoundCompleted`, `TournamentCompleted`, `TournamentCancelled`
**Venue:** `VenueListed`, `AvailabilityPublished`, `VenueUnlisted`, `BookingRequested`, `VenueBooked`, `BookingCancelled`, `BookingCompleted`
**Officiating:** `OfficialAssignmentOffered`, `AssignmentAccepted`, `AssignmentDeclined`, `AssignmentFulfilled`

### Commerce
`PaymentInitiated`, `PaymentAuthorized`, `PaymentSucceeded`, `PaymentFailed`, `PaymentRefunded`, `RefundRequested`, `RefundApproved`, `DuesCharged`, `DuesPaid`, `DuesOverdue`, `PayoutInitiated`, `PayoutSettled`

### Communication
`ChannelCreated`, `MessagePosted`, `AnnouncementPosted`, `MessageRemoved`, `ChannelArchived`

### EOS *(intelligence layer — produced by the AI context as it observes/acts)*
`RecommendationGenerated`, `OperationalInsightRaised`, `AIActionDrafted`, `AIActionApproved`, `AIActionExecuted`

### Analytics *(signals; often infrastructural facts surfaced for measurement)*
`SearchPerformed`, `NotificationRequested`, `NotificationDelivered`, `ReputationSignalRecorded`, `ReputationUpdated`

### Administration
`DisputeRaised`, `DisputeResolved`, `ContentReported`, `ReportReviewed`, `ModerationActionTaken`, `PolicyUpdated`, `AuditEntryRecorded`

> **Note on clustering:** "Competition" here is the broad operational cluster (the live operational lifecycle), consistent with the Capability Map treating Competition & Scheduling as the differentiating core. Analytics/EOS events are deliberately separated because they are **derived/observational**, never the source of a core invariant.

---

## 7. Event Contracts

Domain events are a **published language** (Domain Model §8). To serve as a durable integration backbone and EOS feed, every event adheres to naming conventions and carries standard metadata. *(This describes the contract conceptually — the wire format and schema mechanics are an architecture-phase concern.)*

### Naming conventions

- **Past tense, always.** An event is a fact that already happened: `RegistrationConfirmed`, not `ConfirmRegistration` (that's a command) and not `RegistrationConfirm`.
- **Ubiquitous Language only.** Event names use the exact domain vocabulary (`PlayerJoinedCommunity`, `VenueBooked`). No technical or UI terms.
- **Aggregate-rooted.** The name centres on the aggregate/concept that emitted it (`Fixture…`, `Payment…`, `Membership…`), so provenance is obvious.
- **Specific over generic.** Prefer `PaymentRefunded` over `PaymentUpdated`. Events describe a meaningful business change, not a CRUD mutation.

### Required metadata (conceptual envelope every event carries)

| Field | Purpose |
|---|---|
| **Event ID** | Globally unique identifier for this event occurrence — enables idempotent, exactly-once-effect consumption. |
| **Event Name & Version** | The published type and its schema version — so the contract can evolve compatibly (see below). |
| **Occurred-At Timestamp** | When the fact happened (business time), distinct from when it was processed — essential for ordering, sagas, and analytics. |
| **Actor** | The role-in-scope (or the EOS principal) that caused it — for attribution, audit, and RBAC traceability (Capability Map §7). |
| **Correlation ID** | Ties together all events belonging to one business process/saga (e.g., a whole Registration+Payment flow) — the thread that makes long-running processes observable. |
| **Causation ID** | The ID of the command/event that directly caused this one — reconstructs cause-and-effect chains. |
| **Tenant / Scope Context** | The Community/Club/Venue/Platform scope the event belongs to — enforces scope isolation and multi-tenant separation (Capability Map §7). |
| **Subject Reference(s)** | Identity references to the aggregate(s) the event concerns (by identity, never embedded state — Domain Model §5). |
| **Payload (domain-meaningful)** | The minimal facts of what changed, in domain terms — no provider/implementation leakage. |

### Contract evolution rules

- **Additive, backward-compatible change is the default.** New optional fields may be added; existing fields are never repurposed or removed within a version.
- **Breaking change ⇒ new version**, with old and new coexisting through a deprecation window. Consumers declare the version they understand.
- **Cross-context events are the strictest** — they are the published backbone (§4) and must evolve most conservatively. Internal-only events may iterate more freely within their owning context.

> **Why this rigour:** the event stream is simultaneously the **integration contract** between contexts and the **observation feed** for EOS. Both depend on events being uniquely identifiable, correlatable, attributable, scope-tagged, and versioned. Get the envelope right and sagas, audit, multi-tenancy, and intelligence all become tractable.

---

## 8. EOS Observation Layer

The EOS/AI context is a **pure observer and constrained actor** over the event stream (Domain Model §7; Capability Map §6). It subscribes to the backbone, builds understanding, and engages via the autonomy ladder — **Answer → Draft → Supervised Action** — always bound by the same invariants and RBAC as a human. **EOS can never bypass a domain rule** (DM §9.38–39): its supervised actions are issued as commands through the owning aggregate, which still validates them.

For each observed event family: **Knowledge gained**, **Possible recommendation**, **Possible draft action**, **Possible future supervised action**.

| Observed Event(s) | Knowledge gained | Recommendation (Answer/insight) | Draft action (human approves) | Supervised action (EOS band, within rules) |
|---|---|---|---|---|
| `UserRegistered`, `ProfileCompleted` | Who the user is; sport/level/location | Suggest communities/events to a new player | Draft a personalized onboarding shortlist | Auto-curate the personalized discovery feed |
| `MembershipActivated`, `MemberLeftCommunity` | Community growth & churn dynamics | "These members are at churn risk" | Draft re-engagement outreach | Auto-send retention nudges within policy |
| `EventPublished`, `PlayerRegistered`, `EventReachedCapacity` | Fill velocity vs. capacity | "This event likely won't fill" / pricing insight | Draft a promo / price/time adjustment | Auto-open recurring events; auto-adjust within policy bounds |
| `PlayerRegistered` (Pending) aging, `PaymentFailed` | Unpaid/abandoned registrations | "N registrations unpaid for 48h" | Draft payment-reminder messages | Auto-chase unpaid registrations on a schedule |
| `RegistrationWithdrawn`, `PlayerWaitlisted` | Demand & churn at event level | Waitlist outlook | Draft waitlist-promotion batch | Auto-promote waitlist on withdrawal (already a policy; EOS optimizes timing) |
| `TournamentEntryClosed`, `BracketGenerated`, `FixturesScheduled` | Competition structure & constraints | "This format suits these entrants" | Draft a conflict-free schedule (venues/officials/rest) | Auto-reschedule fixtures around rainouts/cancellations |
| `ResultRecorded`, `StandingsUpdated`, `RoundCompleted` | Competition progression | Standings implications | Draft next-round schedule & announcements | Auto-progress rounds & publish standings on result |
| `BookingRequested`, `VenueBooked`, `BookingCancelled` | Venue utilization & demand | "Your Tuesday slots are underused" | Draft availability/pricing changes to fill gaps | Auto-accept matching requests; dynamic pricing within policy |
| `OfficialAssignmentOffered`, `AssignmentDeclined` | Official availability & match quality | "Best-fit officials for these fixtures" | Draft official assignments | Auto-assign best-fit official within rules |
| `PaymentSucceeded`, `PaymentFailed`, `DuesOverdue` | Cash flow, friction, arrears | "Checkout friction here" / outstanding report | Draft dues/payment reminders; policy refunds | Auto-send reminders; cash-flow forecasting feeds proactive ops |
| `EventCancelled`, `PaymentRefunded` | Cancellation & refund patterns | Refund-rate/risk by organizer/event type | Draft refund communications | Auto-issue policy-driven refunds (within strict policy) |
| `MessagePosted`, `AnnouncementPosted` | Conversation load & questions | Channel summaries; "needs a reply" | Draft replies & announcements | Auto-answer routine FAQs in-channel |
| `NotificationDelivered` + engagement | Channel/time engagement | Over/under-notification insight | Draft digest content & timing | Prioritize, bundle, and time-optimize delivery |
| `ParticipantMarkedNoShow`, `AssignmentFulfilled`, `ReputationUpdated` | Reliability & conduct | Reliability-aware matching; risk flags | *(none — reputation is derived, never drafted)* | Continuously maintain reputation/skill (observe-only) |
| `ContentReported`, `ModerationActionTaken` | Abuse/fraud signals | Surface anomalies to operators | Draft moderation actions for operator review | Auto-flag/quarantine within strict policy + full audit |
| Cross-cutting (`Correlation`-linked sagas) | End-to-end process health | "Bookings stalling at payment" | Draft operational fixes | Proactively heal stuck processes within policy |

### Guardrails on the EOS layer

- **Observe-only by default.** EOS reads the stream and builds read-models/insights without side effects until explicitly granted higher rungs in a scope.
- **Acts only through aggregates.** Every Draft/Supervised action becomes a **command** the owning aggregate validates against its invariants — EOS has no privileged path. A drafted schedule still cannot start a tournament without a valid bracket; an auto-refund still cannot violate the cancellation policy.
- **Bound by RBAC and scope.** EOS is a principal under the (Capability × Scope × Role) model (Capability Map §7); it can do nothing a human in that scope couldn't, and only where granted.
- **Privacy-respecting.** EOS sees only what the requesting actor is entitled to see (DM §9.38); it never crosses privacy boundaries.
- **Auditable & reversible.** `AIActionDrafted` / `AIActionApproved` / `AIActionExecuted` are themselves events — every EOS action is attributable, reviewable, and (for supervised actions) overridable.
- **Removable.** Switch EOS off and every flow in §3 still runs end-to-end by human action. This is the modular-and-replaceable guarantee, expressed at the behavioural level.

> **Autonomy advances one rung at a time, earned per capability and per scope** (Capability Map §5–6). A capability reaches Supervised Action only after its Answer and Draft rungs are trusted — and even then, the domain rules hold absolutely.

---

## 9. Future Evolution

The event-storming model is built so new capabilities **plug into the stream without changing existing domains** — the behavioural expression of the "extension over mutation" discipline (Domain Model §10; Capability Map §8).

### New capabilities subscribe; they don't intrude

A new capability arrives as a **new consumer of existing events** (and, where it has its own behaviour, an emitter of new events). Because contexts integrate _only_ through the published event backbone (§4), a new context can be added by subscribing to events that already flow — with **zero change** to the emitters. Examples that drop in cleanly:

- **Sponsorship & Monetization** — subscribes to `MembershipActivated`, `EventPublished`, `PaymentSucceeded`; emits its own `SponsorshipActivated`, `RevenueSplitApplied`. Existing flows are untouched.
- **Marketplace** — subscribes to Venue/Discovery events; emits `ListingCreated`, `OfferMade`. Booking invariants are unchanged.
- **First-class Trust & Safety** — subscribes to `ContentReported`, `PaymentRefunded`, behavioural signals; emits richer detection events. Moderation flow (3.16) extends, doesn't break.
- **Live Experience / Media** — subscribes to `FixtureStarted`, `ResultRecorded`; emits spectating events. Explicitly post-V1, addable without core change.

### New events extend the language compatibly

When a new capability needs new facts, they are **added** to the taxonomy (§6) and emitted with the standard envelope (§7). Existing consumers ignore events they don't recognise; new consumers pick them up. The contract-evolution rules (§7) ensure additive change never breaks existing subscribers.

### EOS deepens without disturbing the core

EOS gains new observation points simply by subscribing to any newly emitted events, and climbs autonomy rungs within its own authority (Capability Map §6). Adding intelligence — new insights, new drafts, new supervised actions — is always a change **inside the EOS context**, never a change to the domains it observes. The core stays closed to modification, open to observation.

### Sagas compose without rewrites

New long-running processes are **new sagas** that listen to existing events and issue commands through existing aggregates. They add coordination, not new invariants (those stay in aggregates). A future "Season Renewal" or "Sponsorship Settlement" saga composes over the existing stream without altering any flow in §3.

### The disciplines that keep this true

1. **Events are the only integration surface** — no context reaches into another's state, so new contexts attach via subscription, never via intrusion.
2. **Events are a versioned, additive published language** — new facts extend the vocabulary; old facts keep their meaning.
3. **Invariants live in aggregates, coordination lives in sagas, intelligence lives in EOS** — three separable layers, so each evolves independently.
4. **EOS stays a pure observer/constrained actor** — deepening intelligence never loosens a domain rule.

> In five years SportsOS will emit events not imagined today and host contexts not yet conceived — but `PaymentSucceeded` will still unblock a registration, `BracketGenerated` will still precede a tournament start, and every new capability will join the conversation by **listening to the stream**, not by reaching into the core. The business behaviour grows outward from a stable, event-driven spine.

---

_End of Event Storming v1.0. This document models business behaviour over time only — commands, events, policies, sagas, and observation. It is consistent with, and must remain aligned to, the Domain Model (`domain-model.md`) and Capability Map (`capability-map.md`), and feeds the forthcoming architecture phase (`architecture.md`). It specifies no APIs, data structures, message formats, or implementation._
