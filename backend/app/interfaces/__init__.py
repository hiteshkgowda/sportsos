"""
Interfaces layer — transport adapters (outermost layer).

Translates external requests into application Commands/Queries and
application results into external responses. The application layer
knows nothing about HTTP, WebSocket, or any transport.

Sub-packages:
  http/       — FastAPI routers, one per bounded context.
                Handles request parsing, response serialization,
                rate limiting, and auth token extraction.
  websocket/  — WebSocket handlers for real-time communication
                (messaging, live standings, event updates).

Interface rules:
  - Only imports application/ (command/query objects + DTOs).
  - Never imports domain/ directly — goes through application/.
  - Auth token is validated here; the identity is propagated as
    an authenticated actor context into the application layer.
  - Pagination is enforced at this layer for all list endpoints.
  - Rate limiting is applied at this layer on sensitive operations.
"""
