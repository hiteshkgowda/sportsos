"""
Activity bounded context — domain layer.

Owns: Event aggregate (single sporting activities), Registration,
      Waitlist, capacity enforcement.

Key aggregates (domain-model.md §3.6):
  Event — aggregate root. Owns Registrations and Waitlist.
          Enforces: confirmed Registrations ≤ Capacity (invariant §9.11).
          The atomic unit of "something happening."

Distinguished from Competition/Fixture:
  Event  — a standalone activity (pickup match, training, social).
  Fixture — a contest within a Tournament's structure (see competition/).

Key domain events (domain-model.md §6):
  EventDrafted, EventPublished, EventRegistrationOpened,
  EventReachedCapacity, EventCompleted, EventCancelled,
  PlayerRegistered, RegistrationConfirmed, PlayerWaitlisted,
  WaitlistPromoted, RegistrationWithdrawn, ParticipantCheckedIn.

Invariants (domain-model.md §9.10–16):
  - No duplicate active Registration per User per Event.
  - Confirmed Registrations ≤ Capacity; beyond capacity → Waitlist.
  - Paid-event Registrations confirm only after PaymentSucceeded.
  - Waitlist promotion is order-preserving (FIFO by eligibility).
  - Registration only possible while EventRegistrationOpen.

This package will contain:
  entities.py      — Event, Registration, WaitlistEntry entities.
  value_objects.py — Capacity, RegistrationStatus, CancellationPolicy, etc.
  events.py        — Domain events for the activity context.
  exceptions.py    — CapacityExceeded, DuplicateRegistration, etc.
  repository.py    — EventRepository port.
  services.py      — CapacityService, WaitlistService.
"""
