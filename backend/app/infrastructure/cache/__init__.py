"""
Cache adapter — Redis implementation.

Implements the CachePort defined in shared/ (or application/).
Used for:
  - Read-model caching (discovery feeds, standings, dashboards).
  - Session tokens.
  - Rate-limit counters.
  - Distributed locks (e.g., preventing double-booking race conditions).
  - Celery broker and result backend.

Cache is NEVER a source of truth — it is a performance layer over
the write model, invalidated by domain events (architecture.md §9).
"""
