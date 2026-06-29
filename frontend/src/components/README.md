# components/

**Owner:** Frontend
**Purpose:** Shared, reusable UI components used across multiple features.

## Structure (populated as components are built)

```
components/
├── ui/           # shadcn/ui base components (Button, Input, Card, Dialog, etc.)
│                 # Generated via: npx shadcn@latest add <component>
│                 # Never modify generated files directly — extend instead.
│
├── layout/       # Page-level layout components (Sidebar, Header, Footer, Nav).
│
├── forms/        # Shared form primitives (FormField, FormError, etc.)
│                 # Built on react-hook-form + zod.
│
├── feedback/     # Loading states, empty states, error boundaries, toasts.
│
└── data/         # Tables, lists, pagination (built on TanStack Table).
```

## Rules

- Components here must be **generic and reusable** — no business domain logic.
- Business-specific components belong in `features/<domain>/components/`.
- All components are typed with strict TypeScript — no `any`.
- Accessible by default (WCAG AA target — keyboard nav, ARIA labels, focus management).
- shadcn/ui components are the baseline; use Radix UI primitives directly when shadcn doesn't cover a case.
