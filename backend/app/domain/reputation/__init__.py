"""
Reputation bounded context — domain layer.

Owns: Reputation signals, ReputationScore, SkillRating evolution.
Reputation is DERIVED from recorded facts — it is observed, never
authored directly (capability-map.md §6, AI overlay table: reputation
never reaches Draft or Supervised rungs).

Key domain events (domain-model.md §6):
  ReputationSignalRecorded, ReputationUpdated.

Sources of reputation signals (via event subscriptions):
  ParticipantCheckedIn, ParticipantMarkedNoShow,
  AssignmentFulfilled, ResultRecorded.

Domain rules:
  - Reputation cannot be set arbitrarily — it must derive from
    observable, recorded events.
  - Privacy: a User controls the visibility of their reputation data.

This package will contain:
  entities.py      — ReputationProfile entity (per User).
  value_objects.py — ReputationScore, SkillRating, ReputationSignal,
                     SignalSource, SignalWeight.
  events.py        — Domain events for the reputation context.
  repository.py    — ReputationRepository port.
  services.py      — SignalAccumulationService, RatingDerivationService.
"""
