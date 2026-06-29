# Docker

**Owner:** DevOps / Backend
**Purpose:** Container definitions and compose files for all SportsOS services.

## Files

| File | Purpose |
|------|---------|
| `docker-compose.yml` | Full production-like stack (all services). |
| `docker-compose.dev.yml` | Development dependencies only (Postgres, Redis, MinIO, Mailpit, Qdrant). Backend and frontend run natively for hot reload. |

## Development workflow

```bash
# Start infrastructure dependencies only
docker compose -f infrastructure/docker/docker-compose.dev.yml up -d

# Stop
docker compose -f infrastructure/docker/docker-compose.dev.yml down

# Destroy volumes (reset all data)
docker compose -f infrastructure/docker/docker-compose.dev.yml down -v
```

## Service access

| Service | URL / Port | Credentials |
|---------|-----------|-------------|
| PostgreSQL | `localhost:5432` | `sportsos` / `sportsos` |
| PostgreSQL (test) | `localhost:5433` | `sportsos` / `sportsos` |
| Redis | `localhost:6379` | — |
| MinIO (S3) | `localhost:9000` | `minioadmin` / `minioadmin` |
| MinIO Console | `http://localhost:9001` | |
| Mailpit (SMTP) | `localhost:1025` | — |
| Mailpit (UI) | `http://localhost:8025` | |
| Qdrant | `localhost:6333` | — |

## Future additions (later milestones)

- `Dockerfile` for the backend API (production multi-stage build).
- `Dockerfile` for the frontend (Next.js standalone).
- Prometheus + Grafana for local observability.
