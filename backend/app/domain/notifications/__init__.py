"""
Notifications bounded context — domain layer.

Owns: Notification intent, delivery preferences, notification lifecycle.
Driven entirely by Domain Events from all other contexts — it translates
business facts into timely, preference-aware, multi-channel messages.

Key domain events (domain-model.md §6):
  NotificationRequested, NotificationDelivered.

Invariants (domain-model.md §9.36):
  - Delivery respects per-category, per-channel preferences.
  - Essential transactional/legal notices are always delivered
    regardless of preferences.

Design note: Notifications is a pure downstream consumer of the event
backbone (capability-map.md §4). Nothing core depends on it; it can
evolve or be replaced freely.

This package will contain:
  entities.py      — Notification, NotificationPreference entities.
  value_objects.py — NotificationChannel (in-app/email/sms/push),
                     NotificationCategory, DeliveryStatus.
  events.py        — Domain events for the notifications context.
  exceptions.py    — NotificationDeliveryFailed, etc.
  repository.py    — NotificationRepository, PreferenceRepository ports.
  services.py      — PreferenceFilterService (category + channel gating).
"""
