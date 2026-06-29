# Alembic — Database Migrations

**Owner:** Backend / Infrastructure
**Technology:** Alembic + SQLAlchemy 2.x async

## Purpose

Manages PostgreSQL schema migrations for SportsOS. Every change to the database schema is expressed as a versioned, reviewable migration file — never applied manually.

## Structure (populated in later milestones)

```
alembic/
├── env.py            # Alembic environment — loads async SQLAlchemy engine.
├── script.py.mako    # Migration file template.
├── alembic.ini       # Configuration (points to DATABASE_URL env var).
└── versions/         # Generated and authored migration files.
    └── XXXX_description.py
```

## Conventions

- Migrations are **reviewed before committing** — never commit auto-generated migrations blindly.
- Each migration has a descriptive name: `0001_create_users_table.py`.
- Every migration includes both `upgrade()` and `downgrade()`.
- Migrations are **idempotent** where possible (use `IF NOT EXISTS`).
- Scope-filtering columns (`scope_id`, `community_id`, etc.) are **indexed** from day one.

## Commands

```bash
# Generate a new migration (review the output before committing)
alembic revision --autogenerate -m "description"

# Apply all pending migrations
alembic upgrade head

# Roll back one step
alembic downgrade -1

# Check current revision
alembic current
```
