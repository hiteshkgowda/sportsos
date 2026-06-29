"""
Domain layer — the innermost layer of the hexagonal architecture.

Contains the business domain of SportsOS, organized by bounded context.
This layer has NO dependencies on any outer layer, framework, or external
system. It is the expression of docs/domain-model.md in code.

Each sub-package corresponds to one bounded context:
  identity/       — User identity, roles, verification.
  community/      — Communities, clubs, teams, memberships.
  activity/       — Events (single sporting activities), registrations.
  competition/    — Tournaments, fixtures, formats, standings, results.
  venue/          — Venues, availability, bookings.
  officiating/    — Officials, assignments.
  payments/       — Payment meaning, dues, payouts (NOT processing).
  communication/  — Channels, messages, announcements.
  notifications/  — Notification intent and preferences.
  discovery/      — Search and recommendation models.
  reputation/     — Reputation and skill signals.
  analytics/      — Operational analytics models.
  eos/            — Sports Intelligence (EOS/AI) domain concepts.
  administration/ — Trust, safety, disputes, policy.

Domain invariants: docs/domain-model.md §9 (39 rules).
Ubiquitous Language: docs/domain-model.md §2.
"""
