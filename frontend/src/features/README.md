# features/

**Owner:** Frontend
**Purpose:** Feature modules organized by bounded context — each feature owns its own components, hooks, API calls, and types.

## Structure

Each feature module mirrors a backend bounded context:

```
features/
├── auth/           # Identity & authentication (login, register, verify)
├── community/      # Communities, clubs, discovery
├── activity/       # Events and registration
├── competition/    # Tournaments, brackets, fixtures, standings
├── venue/          # Venues and booking
├── team/           # Teams and rosters
├── messaging/      # Channels and direct messages
├── notifications/  # Notification inbox and preferences
├── profile/        # User profile and reputation
├── payments/       # Payment flows and receipts
├── analytics/      # Organizer and club dashboards
├── eos/            # AI assistant interface
└── admin/          # Platform administration (Platform Admin only)
```

## Per-feature structure (template)

```
features/<domain>/
├── components/   # Domain-specific UI components
├── hooks/        # React hooks for this feature's data
├── api/          # TanStack Query hooks + API client calls
├── schemas/      # Zod validation schemas (mirrors backend DTOs)
├── types/        # TypeScript types for this feature
└── index.ts      # Public exports (barrel file)
```

## Rules

- A feature may import from `components/` (shared UI) but NOT from another feature directly.
- Cross-feature communication happens via URL state or global stores (`stores/`).
- All API calls are made via TanStack Query — never raw fetch in a component.
- Zod schemas must match the backend Pydantic schemas exactly (types are the contract).
