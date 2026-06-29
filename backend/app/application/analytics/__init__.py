"""
Analytics application layer.

Commands:
  RebuildProjection (internal, admin-triggered).

Queries:
  GetOrganizerDashboard, GetEventSummary, GetTournamentReport,
  GetVenueUtilizationReport, GetCommunityHealthReport,
  GetPlatformHealthDashboard (Admin).

Note: Analytics is driven by events — its projections are updated
reactively. Queries here serve dashboards; write-side is
event-subscription-driven and managed in infrastructure/.
"""
