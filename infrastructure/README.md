# Infrastructure

**Owner:** DevOps
**Purpose:** All infrastructure configuration, container definitions, and IaC for SportsOS.

## Structure

```
infrastructure/
├── docker/       # Docker Compose files for local dev and production-like stacks.
├── terraform/    # Infrastructure-as-Code for AWS (Scale phase).
└── monitoring/   # Observability stack configuration (Prometheus, Grafana, OTel).
```

## Architecture alignment

Infrastructure choices follow the **Replaceable Infrastructure** principle (architecture.md §1.6) and the **Scalability Roadmap** (architecture.md §10):

- **Developer Laptop** → `docker-compose.dev.yml` (dependencies only).
- **Single Server** → `docker-compose.yml` (full stack).
- **Cloud** → Terraform (ECS + RDS + ElastiCache + S3 + CloudFront).
- **Global Scale** → Multi-region Terraform modules + CDN + regional DB read replicas.

All external systems (Postgres, Redis, Qdrant, MinIO, Mailpit) are accessed via ports/adapters in `backend/app/infrastructure/external/` — swapping the underlying service never touches the domain or application layers.
