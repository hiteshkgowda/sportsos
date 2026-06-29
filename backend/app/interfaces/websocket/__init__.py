"""
WebSocket interface — real-time connections.

Handles:
  - Channel messaging (community/event/team/tournament channels).
  - Live standings and bracket updates during tournaments.
  - Live event notifications (e.g., waitlist promotions, result posts).

WebSocket sessions authenticate via JWT query param or handshake header.
Actor context + scope are validated before any subscription is accepted.
"""
