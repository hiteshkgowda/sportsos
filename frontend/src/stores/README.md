# stores/

**Owner:** Frontend
**Purpose:** Global client-side state managed with Zustand. Server state is managed by TanStack Query — stores are for UI state that must survive route transitions.

## Contents (populated as needs arise)

```
stores/
├── auth.store.ts     # Authenticated actor (user ID, roles, tokens).
├── ui.store.ts       # Global UI state (sidebar open/close, theme).
└── scope.store.ts    # Current active scope context.
```

## Rules

- Stores contain **UI/client state only** — never cache server data here (TanStack Query owns that).
- Each store is a Zustand slice with strongly-typed state and actions.
- Stores are persisted to sessionStorage where appropriate (auth tokens).
