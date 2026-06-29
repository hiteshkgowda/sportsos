# Monitoring

**Owner:** DevOps / Backend
**Purpose:** Observability stack for SportsOS — metrics, traces, and logs.

## Status

Placeholder — populated in the Cloud phase (architecture.md §10).

## Planned components

### Metrics
- **Prometheus** — scrapes FastAPI metrics endpoint (`/metrics`).
- **Grafana** — dashboards for API latency, error rates, queue depth,
  database pool utilization, event backbone throughput.

### Traces
- **OpenTelemetry** — auto-instrumented FastAPI + SQLAlchemy + Redis.
  Correlation IDs from the event envelope (event-storming.md §7) flow
  into trace context so sagas are traceable end-to-end.
- **Tempo / Jaeger** — trace storage backend.

### Logs
- **structlog** output (JSON in production) → **Loki** or a managed sink.
  All logs carry `correlation_id`, `actor_id`, `scope_id` for filtering.

### Alerts
- Payment failures (rate > threshold).
- Dead-letter queue depth (stuck events).
- Event backbone processing latency.
- API error rate (5xx).
- Database connection pool exhaustion.

## Local dev observability

See `docker/docker-compose.dev.yml` for the local Prometheus + Grafana
stack (added in a later milestone).
