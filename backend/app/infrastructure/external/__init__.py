"""
External system adapters — anti-corruption layer.

Each sub-package wraps one external system behind the port interface
defined in application/. The external system's model NEVER leaks into
the domain or application layers (ADR-0004).

Sub-packages:
  payments/  — Payment processor (e.g., Stripe). The ONLY place that
               touches real card processing. Maps provider events to
               domain events (PaymentSucceeded, PaymentFailed, etc.).
  email/     — Email delivery (SMTP / SendGrid / SES).
  sms/       — SMS delivery (Twilio / etc.).
  push/      — Push notifications (FCM / APNS).
  storage/   — Object storage (S3 / GCS / MinIO). Handles upload
               sanitization and signed-URL generation.
  maps/      — Geocoding and distance (Google Maps / Mapbox).
  ai/        — LLM providers (Anthropic / OpenAI / Gemini).
               Multiple providers behind one port — swappable.
  search/    — Full-text search (Postgres FTS / Elasticsearch).
  vector/    — Vector store (Qdrant) for EOS semantic retrieval.
"""
