# SportsOS Backend

**Stack:** FastAPI · PostgreSQL · SQLAlchemy 2.x · Alembic · Redis · Celery · Pydantic v2

**Architecture:** Modular Monolith · Hexagonal/Clean · Domain-Driven Design · Event-Driven

## Structure

```
backend/
├── app/
│   ├── domain/           # Core business domain — entities, value objects,
│   │   │                 # domain events, invariants. No external dependencies.
│   │   ├── identity/     # User identity & roles
│   │   ├── community/    # Communities, clubs, teams, memberships
│   │   ├── activity/     # Events & registrations
│   │   ├── competition/  # Tournaments, fixtures, brackets, standings
│   │   ├── venue/        # Venues, availability, bookings
│   │   ├── officiating/  # Officials & assignments
│   │   ├── payments/     # Payment meaning (not processing)
│   │   ├── communication/# Channels, messages
│   │   ├── notifications/# Notification intent & preferences
│   │   ├── discovery/    # Search & recommendations
│   │   ├── reputation/   # Reputation & skill signals
│   │   ├── analytics/    # Analytics projections
│   │   ├── eos/          # Sports Intelligence (AI observer)
│   │   └── administration/ # Trust, safety, disputes, audit
│   │
│   ├── application/      # Use cases (commands + queries), sagas, ports.
│   │   └── <same 14 contexts>
│   │
│   ├── infrastructure/   # Adapters — persistence, events, cache, externals.
│   │   ├── persistence/  # SQLAlchemy repositories (per context)
│   │   ├── events/       # In-process event dispatcher (broker-ready)
│   │   ├── cache/        # Redis adapter
│   │   └── external/     # Anti-corruption: payments, email, AI, search...
│   │
│   ├── interfaces/       # Transport adapters
│   │   ├── http/         # FastAPI routers (per context)
│   │   └── websocket/    # Real-time connections
│   │
│   └── shared/           # Shared kernel (imported by all layers)
│       ├── domain/       # Entity, AggregateRoot, ValueObject, DomainEvent
│       ├── events/       # EventBus protocol, IntegrationEvent envelope
│       ├── exceptions/   # Exception hierarchy
│       ├── security/     # RBAC types: Capability × Scope × Role
│       ├── types/        # Common ID types, CorrelationId
│       ├── config/       # Pydantic Settings
│       └── logging/      # Structured logging (structlog)
│
├── tests/
│   ├── unit/             # Pure logic — no I/O
│   ├── integration/      # Real Postgres + Redis
│   └── e2e/              # Full stack via HTTP
│
├── alembic/              # Database migrations
└── pyproject.toml        # All tooling config (Ruff, Mypy, Pytest)
```

## Dependency rule

```
interfaces/ → application/ → domain/
infrastructure/ → domain/ + application/ (implements ports)
shared/ ← all layers (shared has no project dependencies)
```

Never import application/ from domain/. Never import infrastructure/ from domain/ or application/. This is enforced by import linting.

## Development

```bash
# Install
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Lint
ruff check . --fix && ruff format .

# Type check
mypy app/

# Test
pytest tests/unit/            # fast, no I/O
pytest tests/integration/     # requires Postgres + Redis (see docker-compose.dev.yml)
pytest tests/                 # all

# Run dev server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

See [../CONTRIBUTING.md](../CONTRIBUTING.md) for the full contribution guide.
See [../docs/architecture.md](../docs/architecture.md) for the full platform design.
