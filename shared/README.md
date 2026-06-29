# shared/

**Owner:** Architecture / Full-Stack
**Purpose:** Cross-language type definitions and contracts shared between the backend, frontend, and agents.

## Status

Placeholder — populated as cross-language contracts are needed.

## Planned structure

```
shared/
└── types/        # Language-agnostic contract definitions.
                  # Source of truth: the backend's Pydantic schemas.
                  # These are used to generate TypeScript types for the frontend.
```

## Design note

The backend Pydantic v2 schemas are the authoritative contract. The frontend TypeScript types in `frontend/src/types/` must mirror them exactly — they ARE the API contract. If a schema diverges from its TS type, it is a bug.

In a future milestone, code generation (e.g., openapi-typescript from the FastAPI OpenAPI spec) may automate this synchronization.
