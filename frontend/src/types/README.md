# types/

**Owner:** Frontend
**Purpose:** Global TypeScript type definitions shared across the application. These are the frontend's expression of the backend domain model.

## Contents (populated per milestone)

```
types/
├── api.ts        # API response envelope types (pagination, errors).
├── auth.ts       # ActorContext, TokenPair, AuthState.
├── scope.ts      # ScopeRef, ScopeType (mirrors backend RBAC types).
├── domain/       # Domain entity types (mirrors backend DTOs exactly):
│   ├── user.ts
│   ├── community.ts
│   ├── event.ts
│   ├── tournament.ts
│   └── ...
└── index.ts      # Re-exports all types.
```

## Rules

- Types here must mirror the backend Pydantic schemas exactly. The types ARE the API contract.
- If the backend schema changes, the corresponding type here changes in the same PR.
- Use `type` imports everywhere (enforced by ESLint `consistent-type-imports`).
- No business logic in types — these are pure structural definitions.
