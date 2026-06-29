"""
HTTP interface — FastAPI routers.

One router per bounded context, registered on the FastAPI application.
All routes are prefixed with /api/v1/{context}/.

Routers (to be created per milestone):
  identity/       — /api/v1/auth, /api/v1/users
  community/      — /api/v1/communities, /api/v1/clubs, /api/v1/teams
  activity/       — /api/v1/events
  competition/    — /api/v1/tournaments
  venue/          — /api/v1/venues
  officiating/    — /api/v1/officials
  payments/       — /api/v1/payments (+ webhook handler)
  communication/  — /api/v1/channels
  notifications/  — /api/v1/notifications
  discovery/      — /api/v1/search, /api/v1/recommendations
  analytics/      — /api/v1/analytics
  eos/            — /api/v1/assistant
  administration/ — /api/v1/admin

Cross-cutting applied at this layer:
  - Authentication middleware (JWT validation → actor context).
  - Request correlation ID injection.
  - Structured request/response logging.
  - Global error handler → consistent error envelope.
  - Rate limiting (slowapi or custom middleware).
"""
