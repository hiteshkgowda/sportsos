"""
Infrastructure layer — adapters for external systems and storage.

Implements the ports defined in application/ using real technology.
Organized by adapter type:

  persistence/    — SQLAlchemy 2.x repositories implementing domain ports.
                    One sub-package per bounded context.
  events/         — Event backbone: in-process dispatcher (Milestone 1.x),
                    later broker-backed (architecture.md §10, ADR-0002).
  cache/          — Redis cache adapter (implements cache ports).
  external/       — Anti-corruption adapters for external systems:
    payments/     — Payment processor adapter (Stripe or configured provider).
    email/        — Email delivery adapter.
    sms/          — SMS delivery adapter.
    push/         — Push notification adapter (FCM/APNS).
    storage/      — Object storage adapter (S3/GCS/MinIO).
    maps/         — Geocoding/maps adapter.
    ai/           — LLM provider adapter (OpenAI/Anthropic/Gemini).
    search/       — Full-text search adapter (Postgres FTS / Elasticsearch).
    vector/       — Vector store adapter (Qdrant).

Infrastructure rules:
  - Imports domain/ and application/ (to implement ports).
  - NEVER imported by domain/ or application/ (dependency rule).
  - External system models are wrapped behind ports; their types never
    leak into application/ or domain/ (ADR-0004, anti-corruption).
  - Every adapter is swappable by changing the binding — not the domain.
"""
