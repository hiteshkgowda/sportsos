# tests/ (top-level)

**Owner:** Engineering
**Purpose:** Cross-service integration and end-to-end tests that span backend and frontend.

## Note on test location

Most tests live **co-located with the code they test**:
- Backend unit + integration + e2e → `backend/tests/`
- Frontend unit → `frontend/src/**/*.test.tsx`

This top-level `tests/` directory is reserved for:

```
tests/
├── e2e/              # Full-stack browser-driven tests (Playwright).
│   ├── auth.spec.ts
│   ├── event_registration.spec.ts
│   └── tournament_flow.spec.ts
│
├── contract/         # API contract tests (backend → frontend type alignment).
│
└── smoke/            # Minimal smoke test suite for deployment validation.
    └── smoke.sh      # Hits health endpoints, runs a basic registration flow.
```

## Tools

- **Playwright** — browser-driven end-to-end tests.
- **Contract tests** — compare FastAPI OpenAPI spec against frontend TypeScript types.
- **Smoke tests** — run post-deployment against staging/production.
