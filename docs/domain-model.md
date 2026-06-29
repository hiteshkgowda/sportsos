# SportsOS — Domain Model

**Status:** Draft v1.0
**Phase:** Milestone 0 — Architecture & Product Definition
**Owner:** Architecture
**Last updated:** 2026-06-29

> This document defines the **business domain** of SportsOS using Domain-Driven Design. It is the conceptual foundation that the data model, APIs, and services must conform to — never the other way around.
>
> It deliberately contains **no database schemas, no API contracts, and no implementation**. Entities here are _domain concepts_, not tables. Relationships are _business relationships_, not foreign keys. When this document says "an Event references a Venue," it makes no claim about how that is stored or transmitted.
>
> Source of truth for product intent: `prd.md`.

---

## 1. Core Domain

### What the business of SportsOS actually is

SportsOS is in the business of **operating community sport** — turning the messy, manual coordination of grassroots and semi-pro sport into a reliable, intelligent system. The defining value is not any single feature (a bracket, a chat, a payment) but the **connected operational lifecycle**: a community forms, it runs events and competitions, people register and pay, fixtures get scheduled at venues with officials, communication flows, results accrue, and reputation builds — all as one coherent, observable system.

The thing that is genuinely hard, genuinely differentiating, and worth building ourselves is the **orchestration of the sporting operation**: the domain logic that governs how communities, events, competitions, registrations, and the people and places involved relate and change state over time, correctly and consistently. That orchestration — plus the intelligence layer that observes and progressively automates it — is the heart of the company.

### Domain classification

We classify subdomains by Evans' distinction so investment follows value.

#### Core Domain (build, own, differentiate — our competitive advantage)

- **Competition & Scheduling** — the structure and progression of events, tournaments, fixtures, and the constraint-aware scheduling of them against time, venues, and officials. This is the hardest and most defensible domain logic.
- **Community & Membership Operations** — how communities form, how people belong, the roles and lifecycle of membership, and the social/operational graph that connects players, organizers, teams, and clubs.
- **Registration & Participation** — the lifecycle of a person (or team) committing to participate: capacity, waitlists, eligibility, confirmation, withdrawal. The connective tissue between people and events.
- **Sports Intelligence (AI)** — the layer that understands the full operational state and progressively automates coordination. Strategically core to the long-term vision, even though it is built _on top of_ the other core domains rather than alongside them.

#### Supporting Domains (necessary, sport-specific, but not the differentiator)

- **Reputation & Identity** — portable sporting identity, reliability and skill signals. Important and sport-specific, but supports the core rather than being the reason customers come.
- **Officiating** — assignment and management of referees/officials. Specific to sport, supports competition.
- **Communication** — contextual messaging tied to operational objects. Custom because it must bind to the domain, but it serves the core rather than leading it.
- **Notifications** — timely, preference-aware delivery across channels.
- **Discovery & Search** — surfacing communities, events, venues, and people. Supports the network; partly powered by the AI core.

#### Generic Domains (necessary, but solved problems — prefer to buy/integrate, wrap behind our language)

- **Payments & Money Movement** — collection, refunds, settlement. Essential and high-stakes, but a generic capability best delegated to specialized providers and wrapped behind our own domain language (we own the _meaning_ of a payment in our context; we do not own card processing).
- **Authentication & Access** — establishing identity and enforcing access (RBAC). A solved, generic concern.
- **Media/File handling** — storage and serving of images and documents.

> **Strategic implication:** Engineering effort concentrates on Competition & Scheduling, Community & Membership, Registration & Participation, and the AI layer. Generic domains are wrapped behind anti-corruption boundaries so providers can change without disturbing the core. (See §7–§8.)

---

## 2. Ubiquitous Language

The official vocabulary. **Each term has exactly one meaning** and must be used consistently across product, design, engineering, and AI. Where everyday usage is ambiguous (e.g., "event," "match," "league"), the definition below is authoritative.

### People & Identity

- **User** — A single authenticated human account. The atomic identity. A User _plays roles_; "User" is never used to mean a specific capacity.
- **Role** — A named capacity a User holds within a scope (e.g., Organizer of a Community, Captain of a Team). Roles grant responsibilities and permissions. A User may hold many Roles. Role ≠ persona; a persona is a product description, a Role is a domain assignment.
- **Player** — A User acting in the capacity of participating in sporting activity. Not a separate account — a role/relationship a User has.
- **Organizer** — A User who creates and runs Communities, Events, and Tournaments. The keystone operational Role.
- **Coach** — A User responsible for a Team's preparation and selection.
- **Referee / Official** — A User who officiates Fixtures neutrally.
- **Venue Owner** — A User who owns/manages a Venue and its availability.
- **Administrator** — A SportsOS platform operator responsible for trust, safety, and platform health. Distinct from a Community-level Organizer.
- **Member** — A User who holds an active Membership in a Community or Club. "Member" always implies a Membership relationship, never mere awareness.

### Organizational Concepts

- **Community** — The durable home for a group organized around sport: a league, a recurring group, or a social hub. The container around which Membership, Events, Communication, and reputation accumulate. **A Community is not a Club and not a Team.**
- **Club** — A formal organization that may field multiple Teams, has Members with (often recurring) dues, and persists across Seasons. A Club is an organizational entity; a Community is its social/operational home. (A Club _has_ a Community presence; not every Community is a Club.)
- **Team** — A named, rostered unit that competes as a single entity. Has a roster of Players and Roles (e.g., Captain). May belong to a Club and/or compete in Tournaments.
- **Membership** — The relationship binding a User to a Community or Club, carrying a status, role(s), and lifecycle. Membership is a first-class concept, not a flag.
- **Roster** — The set of Players assigned to a Team, each with a role on that Team.

### Activity Concepts

- **Event** — A single organized sporting activity with a defined time, place, capacity, and participants (e.g., a pickup match, a training session, a social). The atomic unit of "something happening." An Event is **not** a Tournament and **not** a Fixture.
- **Tournament** — A multi-stage Competition among multiple Teams or Players, governed by a Format, producing Standings and a winner. A Tournament _contains_ Fixtures.
- **Format** — The competitive structure of a Tournament (knockout, round-robin, groups + knockout, league). Determines how Fixtures are generated and how progression works.
- **Fixture** — A single scheduled contest between two sides (Teams or Players) within a Tournament or league. Distinguished from **Event**: an Event is a standalone activity; a Fixture exists _within_ a Competition's structure. (Colloquial "match" maps to Fixture.)
- **Match** — Synonym for **Fixture** in casual language; the canonical term is **Fixture**. ("Match" may appear in UI copy; the domain uses Fixture.)
- **Season** — A bounded time period over which a Community/Club/Competition runs and across which Standings, Membership, and reputation are scoped and reset/renewed.
- **Standing** — A Team's or Player's ranked position within a Tournament/league, derived from Results.
- **Bracket** — The visual/structural arrangement of Fixtures and progression for a knockout Format. A property of certain Tournament Formats, not a universal concept.

### Participation & Commerce

- **Registration** — A Player's or Team's confirmed commitment to participate in an Event or Tournament, with a status and lifecycle (e.g., pending → confirmed → withdrawn). Distinct from **Booking**.
- **Waitlist** — The ordered queue of would-be participants when an Event/Tournament is at capacity; promotion to Registration happens by rule.
- **Booking** — A reservation of a Venue's Time Slot, with a status and lifecycle. **Booking is about space/time; Registration is about participation.** An Event may cause a Booking; they are not the same act.
- **Assignment** — The allocation of a Referee/Official to a Fixture, with acceptance and a lifecycle.
- **Payment** — A movement of money tied to a domain cause (Registration, entry, dues, Booking, official fee), with a status (e.g., succeeded, refunded). The domain owns the _meaning_ and _linkage_ of a Payment; a payment provider owns processing.
- **Dues** — Recurring Membership fees owed to a Club/Community.
- **Settlement / Payout** — The transfer of collected funds to the entitled party (Organizer, Venue Owner, Official) after platform handling.
- **Invitation** — An offer extended to a User to join a Community/Club/Team or to participate, which may be accepted or declined. Distinct from a join **Request** (initiated by the joiner).

### Place, Time & Measurement

- **Venue** — A physical place where sporting activity happens, with a location, facilities, and availability published by a Venue Owner.
- **Time Slot** — A bounded interval of a Venue's availability that can be Booked.
- **Skill Level** — A categorical descriptor of a Player's/Team's standard (e.g., beginner/intermediate/advanced or sport-specific bands), used for matching and eligibility.
- **Skill Rating** — A finer, evolving numeric/graded measure of ability (a Value Object), distinct from the categorical Skill Level.
- **Reputation** — Accumulated, portable signals about a User's reliability and conduct across contexts.
- **Result** — The recorded outcome of a Fixture (e.g., a Score and any sanctions), the source of Standings.
- **Score** — The numeric outcome detail of a Fixture (a Value Object).

### Communication

- **Channel** — A conversation space bound to an operational object (Community, Event, Team, Tournament). Communication lives where context is.
- **Announcement** — A one-to-many broadcast from an authorized Role into a Channel.
- **Notification** — A targeted, preference-aware message delivered to a User across one or more channels in response to a Domain Event. (Distinct from a chat message in a Channel.)

> **Naming discipline:** When two everyday words blur (Event vs. Fixture, Registration vs. Booking, Community vs. Club vs. Team, Skill Level vs. Skill Rating), the team uses the canonical domain term. Code, docs, UI, and AI prompts all adopt this language.

---

## 3. Domain Entities

For each major entity: **Purpose**, **Responsibilities**, **Relationships**, **Lifecycle**, **Ownership**. Entities have identity and continuity through time. (Aggregate roots are marked; consistency boundaries are detailed in §5.)

### 3.1 User  *(Aggregate Root — Identity context)*

- **Purpose:** Represent a single human's persistent identity and sporting profile.
- **Responsibilities:** Hold core identity, profile attributes (sports, Skill Level, location, preferences), and the Roles the human can act in. Own privacy preferences over their data.
- **Relationships:** Holds Memberships; participates via Registrations; may own Venues; may be assigned as Official; appears on Rosters. Reputation attaches to the User.
- **Lifecycle:** Registered → Verified → Active → (Suspended) → (Deactivated/Deleted). Reputation and history persist across Seasons within retention/privacy rules.
- **Ownership:** Owned by the User themselves; governed by the Identity & Access context.

### 3.2 Community  *(Aggregate Root — Community context)*

- **Purpose:** The durable home around which a group's sporting life is organized.
- **Responsibilities:** Define identity, visibility (public/discoverable/private), membership model (open/request/invite), and the Roles within it. Own its Membership roster and its Channel.
- **Relationships:** Has many Memberships (Users); hosts Events and Tournaments; may be the home of a Club; owns a Channel.
- **Lifecycle:** Created → Active → (Archived). Persists across Seasons.
- **Ownership:** Owned by its creating Organizer(s)/Admin Roles within the Community.

### 3.3 Club  *(Aggregate Root — Community context)*

- **Purpose:** Represent a formal sporting organization that persists across Seasons and may field multiple Teams.
- **Responsibilities:** Manage Membership and recurring Dues, own Teams, present brand/identity, maintain operational and financial health across Seasons.
- **Relationships:** Has a Community presence; owns Teams; has Members (with Dues); employs/coordinates Coaches.
- **Lifecycle:** Founded → Active → (Dormant) → (Dissolved), spanning multiple Seasons.
- **Ownership:** Owned by Club administrator Roles.

### 3.4 Team  *(Aggregate Root — Community context)*

- **Purpose:** The unit that competes as one entity.
- **Responsibilities:** Maintain its Roster and Roles (Captain, Coach, Player), its identity, and its eligibility to enter Competitions.
- **Relationships:** Belongs optionally to a Club; has a Roster of Users; enters Tournaments; is a side in Fixtures.
- **Lifecycle:** Formed → Active → (Disbanded). May persist across Seasons or be Season-scoped.
- **Ownership:** Owned by its Captain/Coach/managing Roles.

### 3.5 Membership

- **Purpose:** Bind a User to a Community or Club with status and Role(s).
- **Responsibilities:** Track membership status, granted Roles, join date, and Dues obligations (for Clubs).
- **Relationships:** Connects exactly one User to exactly one Community/Club.
- **Lifecycle:** Requested/Invited → Active → (Suspended) → (Lapsed/Left). Renewable across Seasons.
- **Ownership:** Lifecycle governed by the owning Community/Club; the User consents to and can end it.

### 3.6 Event  *(Aggregate Root — Activity context)*

- **Purpose:** A single organized sporting activity.
- **Responsibilities:** Define time, place (Venue), capacity, Skill Level, pricing, and cancellation policy. Own its Registrations and Waitlist and enforce capacity. Own its lifecycle state.
- **Relationships:** Belongs to a Community; references a Venue (via Booking); has many Registrations; owns a Channel.
- **Lifecycle:** Draft → Published → Registration Open → Full/Closed → Live → Completed → Settled → (Cancelled at any pre-Live point per policy).
- **Ownership:** Owned by the organizing Role within the Community.

### 3.7 Tournament  *(Aggregate Root — Competition context)*

- **Purpose:** A multi-stage Competition producing a result.
- **Responsibilities:** Hold the Format, the set of entrant Teams/Players, the generated Fixtures, progression rules, and Standings. Guarantee structural validity (a started Tournament has a valid Bracket/schedule).
- **Relationships:** Belongs to a Community/Club; has entrant Teams/Players (via entry Registrations); contains Fixtures; produces Standings; consumes Venues (via Bookings) and Officials (via Assignments).
- **Lifecycle:** Draft → Open for Entry → Entry Closed → Scheduled → In Progress → Completed → Settled → (Cancelled).
- **Ownership:** Owned by the organizing Role.

### 3.8 Fixture

- **Purpose:** A single contest within a Competition.
- **Responsibilities:** Identify the two sides, its scheduled Time Slot and Venue, its Officials, and its Result. Enforce that it cannot be Completed without a valid Result.
- **Relationships:** Belongs to a Tournament (the consistency owner); references a Venue/Time Slot (Booking) and Official(s) (Assignment); produces a Result.
- **Lifecycle:** Scheduled → (Rescheduled) → Live → Completed → (Forfeited/Cancelled).
- **Ownership:** Owned by its parent Tournament aggregate.

### 3.9 Registration

- **Purpose:** A confirmed commitment of a Player/Team to participate.
- **Responsibilities:** Track participant identity, status, and linkage to its Payment (where required) and to its Event/Tournament. Enforce no-duplicate participation.
- **Relationships:** Connects a Player/Team to an Event or Tournament; may have an associated Payment.
- **Lifecycle:** Pending → Confirmed → (Withdrawn/Cancelled) → (No-show/Attended). Waitlisted → Promoted → Confirmed.
- **Ownership:** Owned by the Event/Tournament aggregate it belongs to.

### 3.10 Venue  *(Aggregate Root — Venue context)*

- **Purpose:** Represent a bookable physical place.
- **Responsibilities:** Maintain Address/Location, facilities, pricing, and availability (Time Slots). Own its Bookings and prevent conflicting Bookings.
- **Relationships:** Owned by a Venue Owner; has many Bookings; referenced by Events and Fixtures.
- **Lifecycle:** Listed → Active → (Unlisted/Inactive).
- **Ownership:** Owned by the Venue Owner.

### 3.11 Booking

- **Purpose:** A reservation of a Venue Time Slot.
- **Responsibilities:** Hold the reserved Time Slot, status, payer, and linkage to its cause (an Event/Fixture) and Payment.
- **Relationships:** Belongs to a Venue (consistency owner); references the booking party and optionally an Event/Fixture; may have a Payment.
- **Lifecycle:** Requested → Confirmed → (Cancelled) → Completed → Settled.
- **Ownership:** Owned by the Venue aggregate; the booking party holds the claim.

### 3.12 Payment

- **Purpose:** Represent a money movement tied to a domain cause.
- **Responsibilities:** Record amount (Money), payer, payee, cause (Registration/entry/Dues/Booking/fee), and status. Maintain the link between business cause and money outcome. **Does not perform processing** — it represents the domain meaning of a processing result.
- **Relationships:** Caused by a Registration, Booking, Dues, or Assignment; settles to a payee via Payout.
- **Lifecycle:** Initiated → Authorized → Succeeded → (Refunded/Partially Refunded/Failed) → Settled (via Payout).
- **Ownership:** Owned by the Payments context; wraps the external provider.

### 3.13 Assignment

- **Purpose:** Allocate an Official to a Fixture.
- **Responsibilities:** Track offered/accepted status, the Official, the Fixture, and fee linkage.
- **Relationships:** Connects an Official (User) to a Fixture; may have a Payment (fee).
- **Lifecycle:** Offered → Accepted/Declined → Fulfilled → (No-show).
- **Ownership:** Owned by the Officiating context, referencing the Competition context.

### 3.14 Invitation

- **Purpose:** An offer for a User to join or participate.
- **Responsibilities:** Track issuer, recipient, target (Community/Club/Team/Event), and status.
- **Relationships:** Connects an issuing Role to a recipient User and a target.
- **Lifecycle:** Issued → Accepted/Declined/Expired/Revoked.
- **Ownership:** Owned by the context of its target.

### 3.15 Channel

- **Purpose:** A conversation space bound to an operational object.
- **Responsibilities:** Hold the conversation tied to its parent object and enforce participation/visibility consistent with that object's membership.
- **Relationships:** Belongs to exactly one parent (Community/Event/Team/Tournament); has participant Users.
- **Lifecycle:** Created (with its parent) → Active → Archived (with its parent).
- **Ownership:** Owned by the Communication context, scoped to its parent.

---

## 4. Value Objects

Immutable, identity-less concepts defined wholly by their attributes. Two Value Objects with equal attributes are equal. They encapsulate business meaning and invariants (a Money is always amount + currency; a Time Slot's end is always after its start).

- **Money** — An amount plus a Currency. Immutable. Encapsulates rules of monetary arithmetic (no mixing currencies; non-negative where required). Used by Payment, pricing, Dues, fees.
- **Currency** — The unit of money (supports multi-currency localization).
- **Address** — Structured postal/physical location of a Venue.
- **Location** / **GeoPoint** — A geographic coordinate used for distance-based discovery and matching.
- **Time Slot** — A bounded interval (start, end) with the invariant end > start; the unit of Venue availability and Booking.
- **Date Range / Season Window** — A bounded period defining a Season or registration window.
- **Skill Level** — A categorical band (e.g., beginner/intermediate/advanced or sport-specific) used for eligibility/matching.
- **Skill Rating** — An evolving graded/numeric measure of ability, distinct from the categorical Skill Level. Immutable snapshot; a new rating is a new value.
- **Score** — The numeric outcome of a Fixture (sport-specific shape).
- **Result** — The complete outcome of a Fixture (Score plus status such as forfeit/walkover). Immutable once recorded.
- **Ranking / Standing Position** — A computed position within a set, derived from Results.
- **Reputation Score** — A derived, immutable snapshot of reliability/conduct signals.
- **Capacity** — A maximum participant count with associated occupancy semantics.
- **Visibility** — An enumerated policy (public / discoverable / private).
- **Membership Status**, **Registration Status**, **Booking Status**, **Payment Status**, **Fixture Status** — Enumerated lifecycle states with defined allowed transitions (the transitions are domain rules; see §9).
- **Role** — A named capacity + permission set within a scope. (Modeled as a Value Object attached to a Membership/relationship rather than an entity with its own identity.)
- **Contact Detail** — Validated email/phone used for verification and Notifications.
- **Cancellation Policy** — Rules (windows, fees, refund proportions) governing withdrawal — an immutable policy value attached to an Event/Tournament/Venue.

> **Principle:** Concepts with no meaningful identity and no independent lifecycle are Value Objects, even when they feel "important" (e.g., Money, Result). This keeps entities lean and pushes invariants into well-named, immutable types.

---

## 5. Aggregates

Aggregates define **consistency boundaries**: a cluster of objects treated as a single unit for data changes, with one **Aggregate Root** as the only entry point. Invariants _inside_ an aggregate are kept consistent transactionally; consistency _between_ aggregates is eventual, coordinated by Domain Events (§6).

**Design rule applied throughout:** Keep aggregates small. Reference other aggregates by identity, not by containment. Cross-aggregate workflows are choreographed by Domain Events, not by reaching into another aggregate's internals.

| Aggregate Root | Contained (within the boundary) | References (other aggregates, by identity) | Invariants enforced inside |
|---|---|---|---|
| **User** | Profile, Preferences, held Roles, Reputation snapshot | Memberships, Venues owned | Identity uniqueness; valid profile; privacy settings consistent |
| **Community** | Memberships, membership model, Roles, owned Channel ref | Events, Tournaments, Club | Membership model honored; Roles valid; visibility consistent |
| **Club** | Club Roles, Dues policy, owned Teams refs | Community, Members | Dues policy valid; Team ownership consistent |
| **Team** | Roster entries, Team Roles | Club, Tournaments entered | A Player appears once on the Roster; valid Captain |
| **Event** | Registrations, Waitlist, Capacity, Cancellation Policy | Community, Venue (Booking), Channel | Confirmed Registrations ≤ Capacity; no duplicate Registration; valid state transitions |
| **Tournament** | Fixtures, Format, entrant list, Standings | Community/Club, Venues, Officials | Started ⇒ valid Bracket/schedule; Standings derived only from recorded Results; entrant uniqueness |
| **Venue** | Availability (Time Slots), Bookings, pricing | Venue Owner (User) | No two confirmed Bookings overlap the same Time Slot; valid availability |
| **Payment** | Status, Money, cause linkage, Payout linkage | Registration/Booking/Dues/Assignment (cause), payee (User) | Status transitions valid; amount immutable once succeeded; cause always present |
| **Assignment** | Offer/acceptance status, fee linkage | Official (User), Fixture | An Official isn't double-assigned to overlapping Fixtures |
| **Invitation** | Status, target, parties | issuer, recipient, target aggregate | Single active Invitation per (recipient, target) |

### Notable boundary decisions

- **Event owns its Registrations and Waitlist.** Capacity is an invariant that must hold transactionally ("confirmed ≤ capacity"), so Registrations live _inside_ the Event aggregate. A Registration is not its own aggregate root.
- **Tournament owns its Fixtures, Standings, and Bracket.** Structural validity and progression are tournament-wide invariants; Fixtures are not independently consistent of their Tournament. Standings are always _derived_, never independently authored.
- **Venue owns its Bookings.** Double-booking prevention is a per-Venue invariant, so Bookings are inside the Venue boundary even though a Booking is "caused" by an Event/Fixture in another context. The cause is referenced by identity; the reservation's consistency belongs to the Venue.
- **Payment is its own aggregate.** Money movement has its own lifecycle and crosses many causes; it references its cause by identity and never embeds the causing aggregate. This keeps the generic, high-stakes Payments domain isolated behind a clean boundary.
- **Registration ↔ Payment are two aggregates linked by identity and reconciled by events.** A Registration becomes Confirmed in response to a `PaymentSucceeded` event; we do not span a single transaction across both. This is a deliberate eventual-consistency seam (see §8/§9).

---

## 6. Domain Events

Domain Events are the record of **something meaningful that happened** in the business, expressed in past tense and in the Ubiquitous Language. They are the primary mechanism for cross-aggregate and cross-context consistency, and the substrate the AI/Analytics layers observe. (This is a domain catalogue, not a message schema.)

### Identity & Membership

- `UserRegistered`, `UserVerified`, `UserSuspended`, `UserDeactivated`
- `RoleGranted`, `RoleRevoked`
- `MembershipRequested`, `MembershipInvited`, `PlayerJoinedCommunity`, `MembershipActivated`, `MembershipSuspended`, `MembershipLapsed`, `MemberLeftCommunity`

### Community, Club & Team

- `CommunityCreated`, `CommunityVisibilityChanged`, `CommunityArchived`
- `ClubFounded`, `ClubDissolved`
- `TeamFormed`, `PlayerAddedToRoster`, `PlayerRemovedFromRoster`, `CaptainAppointed`, `TeamDisbanded`

### Events & Registration

- `EventDrafted`, `EventPublished`, `EventRegistrationOpened`, `EventReachedCapacity`, `EventRegistrationClosed`, `EventStarted`, `EventCompleted`, `EventSettled`, `EventCancelled`
- `PlayerRegistered`, `RegistrationConfirmed`, `PlayerWaitlisted`, `WaitlistPromoted`, `RegistrationWithdrawn`, `ParticipantCheckedIn`, `ParticipantMarkedNoShow`

### Tournaments & Fixtures

- `TournamentCreated`, `TournamentEntryOpened`, `TeamEnteredTournament`, `TournamentEntryClosed`
- `BracketGenerated`, `FixturesScheduled`, `FixtureRescheduled`
- `FixtureStarted`, `ResultRecorded`, `FixtureCompleted`, `FixtureForfeited`
- `StandingsUpdated`, `RoundCompleted`, `TournamentCompleted`, `TournamentCancelled`

### Venues & Booking

- `VenueListed`, `AvailabilityPublished`, `VenueUnlisted`
- `BookingRequested`, `VenueBooked` (BookingConfirmed), `BookingCancelled`, `BookingCompleted`

### Officiating

- `OfficialAssignmentOffered`, `AssignmentAccepted`, `AssignmentDeclined`, `AssignmentFulfilled`

### Payments & Money

- `PaymentInitiated`, `PaymentAuthorized`, `PaymentSucceeded`, `PaymentFailed`, `PaymentRefunded`
- `DuesCharged`, `DuesPaid`, `DuesOverdue`
- `PayoutInitiated`, `PayoutSettled`

### Communication & Notification

- `ChannelCreated`, `AnnouncementPosted`, `MessagePosted`, `ChannelArchived`
- `NotificationRequested`, `NotificationDelivered` *(delivery is an infrastructural fact, surfaced for analytics)*

### Discovery, Reputation & Intelligence

- `RecommendationGenerated`, `SearchPerformed` *(analytics signal)*
- `ReputationSignalRecorded`, `ReputationUpdated`
- `OperationalInsightRaised` (e.g., under-subscription risk), `AIActionDrafted`, `AIActionApproved`, `AIActionExecuted`

> **Why so many events:** The AI core's value depends on a faithful, event-sourced narrative of platform activity. Naming these events precisely now ensures the intelligence layer later has a rich, well-defined stream to reason over — without retrofitting meaning onto data.

---

## 7. Bounded Contexts

A Bounded Context is a boundary within which a model and its Ubiquitous Language are internally consistent. The same word may mean different things in different contexts; the boundary makes that explicit and safe. Each context owns its aggregates and exposes meaning to others via Domain Events and well-defined contracts.

1. **Identity & Access Context** *(Generic — wrap)*
   - **Owns:** User identity, authentication, Roles, RBAC, verification.
   - **Responsibility:** Establish who a User is and what capacities/permissions they hold. The authority on identity; every other context references Users by identity.

2. **Community Context** *(Core)*
   - **Owns:** Community, Club, Team, Membership, Invitation, Roster.
   - **Responsibility:** Formation and lifecycle of social/organizational units and the belonging relationships within them. Authority on "who belongs to what, in what Role."

3. **Activity (Events) Context** *(Core)*
   - **Owns:** Event, Registration, Waitlist.
   - **Responsibility:** The lifecycle of single sporting activities and participation in them, including capacity and waitlisting.

4. **Competition Context** *(Core)*
   - **Owns:** Tournament, Format, Fixture, Bracket, Standing, Result, tournament-entry Registration.
   - **Responsibility:** Competitive structure, scheduling within the competition, progression, and results. The hardest, most differentiating logic.

5. **Venue & Booking Context** *(Core/Supporting)*
   - **Owns:** Venue, Availability, Time Slot, Booking.
   - **Responsibility:** Supply of space and reservation against it, including conflict prevention. Authority on "is this slot free, and who has it."

6. **Officiating Context** *(Supporting)*
   - **Owns:** Official availability/qualifications, Assignment.
   - **Responsibility:** Matching and allocating Officials to Fixtures.

7. **Payments Context** *(Generic — wrap behind anti-corruption layer)*
   - **Owns:** Payment, Dues, Payout/Settlement, the domain meaning of money movement.
   - **Responsibility:** Represent and reconcile money tied to causes in other contexts; integrate external processors without leaking their model inward.

8. **Communication Context** *(Supporting)*
   - **Owns:** Channel, Message, Announcement.
   - **Responsibility:** Contextual real-time conversation bound to operational objects.

9. **Notifications Context** *(Supporting)*
   - **Owns:** Notification, delivery preferences, channels of delivery.
   - **Responsibility:** Turn Domain Events into timely, preference-aware, multi-channel messages to Users.

10. **Reputation & Identity-Signal Context** *(Supporting)*
    - **Owns:** Reputation signals/scores, participation history aggregation, Skill Rating evolution.
    - **Responsibility:** Build portable, cross-context reputation from events without owning the source operations.

11. **Discovery & Search Context** *(Supporting)*
    - **Owns:** Search indexes and query models over the public surface.
    - **Responsibility:** Make communities, events, tournaments, venues, and people findable, respecting Visibility.

12. **Sports Intelligence (AI) Context** *(Core — strategically)*
    - **Owns:** The reasoning/assistant/recommendation layer and its autonomy ladder.
    - **Responsibility:** Observe the platform's Domain Events and read-models, generate insights/recommendations, and (progressively) draft and execute actions. **Strictly downstream and decoupled:** it consumes from other contexts and issues intent _to_ them through their public contracts; it never embeds itself in their core logic. Replaceable without affecting operations.

> **AI decoupling principle (carried from the master engineering directive):** The AI context is a _consumer and orchestrator_, not an owner of core invariants. Removing it must leave every other context fully operational. This is what keeps intelligence modular and replaceable.

---

## 8. Context Map

How the contexts relate, in DDD relationship terms. Communication between contexts is primarily **asynchronous via Domain Events** (choreography), with **synchronous contracts** only where an operation truly needs an immediate answer.

### Relationship patterns

- **Identity & Access → all contexts:** *Shared Kernel / Open-Host.* Every context consumes a stable, minimal notion of User identity and Roles. Identity is **upstream**; all others are **downstream** conformists on the identity contract.

- **Community → Activity, Competition:** *Customer/Supplier (Community upstream).* Events and Tournaments are created within Communities and depend on Membership/Roles to authorize organizing. They consume `MembershipActivated`, `RoleGranted`, etc.

- **Activity ↔ Venue & Booking:** *Customer/Supplier.* Creating an Event with a Venue requests a Booking; the Venue context confirms via `VenueBooked` or rejects on conflict. Activity is the customer; Venue is the supplier and the authority on slot availability.

- **Competition ↔ Venue & Booking, Competition ↔ Officiating:** *Customer/Supplier.* Scheduling Fixtures requests Bookings and Assignments; both suppliers confirm asynchronously. Competition reconciles its schedule against `VenueBooked` / `BookingCancelled` and `AssignmentAccepted` / `AssignmentDeclined`.

- **Activity & Competition & Venue & Community → Payments:** *Customer/Supplier with an Anti-Corruption Layer.* When money is required (Registration, entry, Booking, Dues, fee), the originating context asks Payments to handle the money for a stated cause. Payments emits `PaymentSucceeded` / `PaymentFailed` / `PaymentRefunded`; the originating aggregate reacts (e.g., `RegistrationConfirmed`). **The external processor's model is fully wrapped** — no other context knows the provider exists. This is the canonical eventual-consistency seam.

- **All operational contexts → Notifications:** *Open-Host / Published Language.* Notifications subscribes to Domain Events platform-wide and turns them into Notifications per User preferences. It depends on the published event language but holds no operational authority.

- **All operational contexts → Communication:** *Partnership-ish, but loosely coupled.* Channels are created alongside their parent objects (`ChannelCreated` follows `CommunityCreated`, `EventPublished`, etc.). Communication conforms to the parents' membership for visibility.

- **All operational contexts → Reputation, Discovery, Sports Intelligence:** *Open-Host / Published Language, downstream consumers.* These three are **pure downstream consumers** of the published Domain Event stream and read-models. They never feed authority back into the core; at most, Sports Intelligence issues _intent_ (drafted actions) into operational contexts **through those contexts' own public contracts**, subject to the same rules and RBAC as a human Role.

### Shape of the map (textual)

```
                 ┌─────────────────────────┐
                 │   Identity & Access      │  (upstream to everyone)
                 └───────────┬─────────────┘
                             │ identity / roles (shared kernel)
        ┌────────────────────┼─────────────────────────────┐
        ▼                    ▼                              ▼
 ┌────────────┐      ┌───────────────┐              ┌──────────────┐
 │ Community  │─────▶│   Activity    │──┐           │ Venue &      │
 │  (Core)    │      │  (Events,Core)│  │  booking  │ Booking      │
 └─────┬──────┘      └──────┬────────┘  └──────────▶│ (Core/Supp.) │
       │                    │                       └──────┬───────┘
       │             ┌──────▼────────┐  booking/officials  │
       │             │ Competition   │─────────────────────┤
       │             │   (Core)      │────────┐            │
       │             └──────┬────────┘        ▼            │
       │                    │           ┌───────────┐      │
       │   money (ACL)      │           │Officiating│      │
       └──────────┬─────────┴──────┐    │ (Supp.)   │      │
                  ▼                ▼    └───────────┘      │
            ┌───────────┐   (events from all contexts)     │
            │ Payments  │◀──────────────────────────────────┘
            │ (Generic) │
            └───────────┘
                  │
   ═══════════════╪══════════════  published Domain Event stream  ══════════════
                  ▼            ▼             ▼              ▼
         ┌──────────────┐ ┌──────────┐ ┌───────────┐ ┌──────────────────┐
         │ Notifications│ │Discovery │ │Reputation │ │ Sports Intelligence│
         │  (Supp.)     │ │ (Supp.)  │ │ (Supp.)   │ │   (AI, Core)       │
         └──────────────┘ └──────────┘ └───────────┘ └──────────────────┘
              (all four: downstream consumers of the published event language)
```

> **Integration principle:** Default to **events (choreography)** for cross-context flow; reserve **synchronous request/response** for true read-time needs (e.g., "is this slot still free at the moment of confirming"). Generic contexts (Payments, Identity) sit behind anti-corruption boundaries so external providers can be swapped without disturbing the core.

---

## 9. Business Rules (Invariants)

Rules that must always hold. They are stated in domain terms; _where_ they are enforced is indicated by the owning aggregate/context. Rules within a single aggregate are enforced transactionally; rules spanning aggregates are upheld via Domain Events and compensating actions.

### Identity, Roles & Access

1. A User is uniquely identified; the same human must not hold two distinct User identities by design.
2. Only a verified User may perform money-bearing or trust-bearing actions (e.g., collect Payments, be assigned as Official).
3. An action is permitted only if the acting User holds a Role granting it **in the relevant scope** (RBAC). Roles are scoped — being an Organizer of Community A grants nothing in Community B.
4. **Only an Organizer (or higher Role) of a Community may publish its Events and Tournaments.**

### Community, Club & Team

5. A User has **at most one active Membership** per Community/Club at a time.
6. Membership transitions follow the allowed lifecycle (e.g., a Lapsed Membership cannot jump straight to Suspended; it must be reactivated first).
7. A Player appears **at most once** on a given Team's Roster.
8. A Team has exactly one Captain at any time (zero only transiently while reassigning).
9. A private Community is joinable only via Invitation or accepted Request; it is never join-able directly.

### Events & Registration

10. **A Player cannot register twice for the same Event** (no duplicate active Registrations).
11. Confirmed Registrations for an Event never exceed its Capacity. Beyond Capacity, requests become Waitlist entries, never Confirmed Registrations.
12. A Registration requiring Payment becomes **Confirmed only after** the corresponding `PaymentSucceeded`; until then it is Pending.
13. Waitlist promotion is **order-preserving**: the earliest eligible Waitlist entry is promoted first when a slot frees.
14. An Event cannot move to **Live** before its scheduled start, nor to **Completed** before it has gone Live.
15. Cancelling an Event triggers refunds and Waitlist closure per its Cancellation Policy; no participant is silently dropped.
16. Registration is only possible while the Event is in **Registration Open**; not in Draft, Closed, Live, or Completed.

### Tournaments & Fixtures

17. **A Tournament cannot start (move to In Progress) without a valid Bracket/schedule** generated from its Format and entrants.
18. Entry into a Tournament closes before scheduling; entrants cannot change after `TournamentEntryClosed`.
19. A side cannot be scheduled in two Fixtures that overlap in time.
20. **A Fixture cannot be Completed without a recorded Result.**
21. **Standings are always derived from recorded Results**, never set independently; a Standing with no supporting Results is invalid.
22. A Tournament is Completed only when all Fixtures required by its Format are Completed (or duly Forfeited).
23. Rescheduling a Fixture must not create a Venue Booking conflict or an Official double-assignment.

### Venues & Booking

24. **No two confirmed Bookings may overlap the same Venue Time Slot** (no double-booking).
25. A Booking can only be confirmed against **published, available** Availability.
26. Cancelling a Booking frees its Time Slot and applies the Venue's Cancellation Policy (including any refund).

### Officiating

27. An Official cannot hold accepted Assignments for two overlapping Fixtures.
28. An Assignment is only Fulfilled if it was first Accepted.

### Payments & Money

29. Every Payment has exactly one domain **cause** (Registration, entry, Dues, Booking, or fee). No causeless money movement.
30. A succeeded Payment's amount (Money) is immutable; changes happen only via Refund, which is itself a recorded event.
31. **A participant is never charged twice for the same cause** (idempotent collection per cause).
32. Money is never mixed across Currencies in a single Payment.
33. A Payout/Settlement to a payee never exceeds the net collected and entitled amount for that payee.
34. Refund obligations created by a cancellation are honored; an Event/Booking is not considered Settled while refunds are outstanding.

### Communication & Notification

35. A User may only post in a Channel whose parent object they belong to (or have a Role permitting it).
36. Notifications respect the recipient's per-category, per-channel preferences; a user who opted out of a category is not notified for it (excepting essential transactional/legal notices).

### Privacy, Visibility & AI

37. Search/Discovery results never expose objects beyond their declared Visibility, nor a User's private data to unauthorized viewers.
38. The Sports Intelligence context must not surface data across privacy boundaries (it sees only what the requesting User is entitled to see).
39. **An AI-initiated action is subject to the exact same invariants and RBAC as the equivalent human action**, and — until the relevant autonomy rung is reached — requires human approval before execution. AI can never bypass a domain rule.

> **Enforcement note:** Single-aggregate invariants (10, 11, 17, 20, 24, 27…) are guaranteed transactionally by their aggregate root. Cross-aggregate invariants (12, 23, 34…) are upheld through Domain Events plus compensating actions, accepting eventual consistency at those documented seams.

---

## 10. Future Evolution (5-Year Horizon)

The model is designed so the domain can grow for years **without breaking existing concepts**. The mechanisms that make this possible:

### Evolution by extension, not mutation

- **New sports, formats, and event types** slot in as new values/strategies behind existing concepts. A new Tournament Format is a new strategy under the stable `Format` concept; a new activity kind is a new `Event` type. Core aggregates (`Tournament`, `Event`, `Registration`) and their invariants stay intact. We add meaning at the edges, never redefine the center.

- **Richer reputation and skill** evolve inside the Reputation context. `Skill Rating` is already separated from categorical `Skill Level`, so introducing sophisticated, sport-specific rating systems (or verified ratings) changes one supporting context and the Value Object's internals — not the entities that reference "a Player's standard."

### New bounded contexts plug into the published event stream

- Because operational contexts already **publish a rich Domain Event language**, entirely new capabilities arrive as **new downstream contexts** that subscribe to existing events — with **zero change** to the core. Likely additions over five years:
  - **Sponsorship & Monetization** (community subscriptions, sponsorships, revenue splits) — consumes membership/financial events.
  - **Marketplace** (venue marketplace, equipment, services) — extends Venue/Discovery without altering booking invariants.
  - **Safeguarding & Trust-and-Safety** as a first-class context — consumes events to detect abuse/fraud; increasingly important as the platform scales into youth sport.
  - **Live Experience / Media** (streaming, spectating) — a new context observing Fixture events; explicitly a V1 non-goal, cleanly addable later.

### The AI context climbs the autonomy ladder without re-architecture

- The Sports Intelligence context is, by design, a decoupled consumer that issues **intent through public contracts under RBAC**. Advancing it from _answer_ → _draft-and-approve_ → _supervised autonomous action_ → (eventually) the **autonomous EOS** is a change **within that one context's authority and policy**, not a change to core domain rules. Every core invariant (§9) continues to bind AI actions exactly as it binds human ones, so increasing autonomy never requires loosening the domain — it requires raising trust and oversight policy. This is precisely what lets intelligence deepen while remaining modular and replaceable.

### Generic domains can be replaced behind their boundaries

- **Payments** and **Identity** sit behind anti-corruption layers. Switching payment providers, adding new settlement models, or adopting new identity standards changes the wrapping, not the domain meaning of `Payment` or `User`. The rest of the platform is insulated.

### Localization and multi-market growth are already structural

- `Money`/`Currency`, `Address`/`Location`, `Time Slot`, and `Season Window` are Value Objects built for multi-currency, multi-timezone, multi-region reality. Expanding to new markets adds data and policy, not new core concepts.

### What we will protect to keep this true

To preserve evolvability, three disciplines hold for the life of the platform:

1. **The Ubiquitous Language is sacred** — terms keep their single meaning; new concepts get new words rather than overloading old ones.
2. **Aggregates stay small and reference by identity** — so new behavior attaches via events, not by enlarging consistency boundaries.
3. **The event stream is the integration backbone** — new value is built by _consuming_ the published narrative, keeping the core closed to modification but open to extension.

> In five years, SportsOS may host capabilities not imagined today — but a `Community` will still mean a Community, a `Registration` will still be a confirmed commitment to participate, and a `Tournament` will still not be allowed to start without a valid Bracket. The domain grows outward from a stable core.

---

_End of Domain Model v1.0. This document defines the business domain only. The data model (`database.md`), API contracts (`api.md`), and system architecture (`architecture.md`) must conform to the concepts, boundaries, and invariants defined here — not the reverse._
