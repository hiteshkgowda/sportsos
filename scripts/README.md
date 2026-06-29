# scripts/

**Owner:** Engineering
**Purpose:** Developer and operational utility scripts.

## Planned contents

```
scripts/
├── setup.sh          # One-command dev environment setup (deps + docker + migrations).
├── seed.py           # Database seeding with realistic test data (uses Factory Boy).
├── reset_db.sh       # Drop and recreate the development database.
├── generate_types.sh # Generate TypeScript types from the FastAPI OpenAPI spec.
├── check_deps.sh     # Verify all required external services are reachable.
└── migrate.sh        # Run Alembic migrations (wraps alembic upgrade head).
```

## Rules

- Scripts are idempotent where possible — safe to run more than once.
- Scripts use environment variables — never hard-code credentials.
- Each script has a `--help` flag describing what it does.
- Scripts that modify production data require `--confirm` flag.
