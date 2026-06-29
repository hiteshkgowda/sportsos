"""
Persistence adapters — SQLAlchemy 2.x implementations of repository ports.

Each bounded context has its own sub-package with:
  models.py      — SQLAlchemy ORM models (NOT domain entities — adapters only).
  repository.py  — Concrete repository implementing the domain port.
  mappers.py     — Mapping between ORM models and domain entities.

Technology: SQLAlchemy 2.x (async), PostgreSQL via asyncpg.
Migrations: Alembic (backend/alembic/).

Persistence rules:
  - ORM models are infrastructure artifacts, not domain objects.
  - One mapper per aggregate; mapping is explicit.
  - All queries are scope-filtered (ADR-0003, multi-tenant isolation).
  - N+1 queries are prohibited — use eager loading or projections.
  - CQRS-ready: command repositories use write models; query handlers
    may bypass the ORM and use projection tables for read-side performance.
"""
