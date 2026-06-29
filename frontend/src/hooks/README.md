# hooks/

**Owner:** Frontend
**Purpose:** Shared React hooks used across multiple features.

## Contents (populated as hooks are built)

```
hooks/
├── use-auth.ts         # Access authenticated actor context.
├── use-scope.ts        # Access current scope (community/club/venue).
├── use-toast.ts        # Toast notification trigger.
├── use-debounce.ts     # Debounce a value for search inputs.
├── use-local-storage.ts# Type-safe localStorage wrapper.
└── use-media-query.ts  # Responsive breakpoint detection.
```

## Rules

- Hooks here must be generic — no feature-specific business logic.
- Feature-specific hooks live in `features/<domain>/hooks/`.
- Each hook is typed strictly and tested in isolation.
