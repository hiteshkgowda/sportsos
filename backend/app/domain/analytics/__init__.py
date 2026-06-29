"""
Analytics bounded context — domain layer.

Owns: Operational analytics read models. A downstream, observe-only
consumer of the event stream — it builds projections for dashboards
and reporting. Nothing core depends on it.

Design note: Analytics produces READ models only. It never writes to
the core domain. All data flows in one direction: events → projections.

Projected views (examples, to be expanded per milestone):
  OrganizerDashboard — registrations, revenue, participation, retention.
  EventSummary       — fill rate, payment completion, no-show rate.
  TournamentReport   — fixture results, standings, attendance.
  VenueUtilization   — slot usage, booking rate, revenue.
  PlatformHealth     — platform-wide operator view.

This package will contain:
  projections.py   — Analytics projection definitions.
  value_objects.py — MetricValue, DateRange, CohortKey, etc.
  events.py        — Any analytics-specific domain events (rare).
  repository.py    — AnalyticsRepository port (read-optimized store).
  services.py      — Projection rebuild service interface.
"""
