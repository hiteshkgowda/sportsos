# SportsOS Frontend

**Stack:** Next.js 15 · React 19 · TypeScript (strict) · Tailwind CSS · shadcn/ui · TanStack Query · Zustand · Framer Motion

**Architecture:** Feature-based modules aligned to bounded contexts · App Router · API-first

## Structure

```
frontend/
├── src/
│   ├── app/          # Next.js App Router — layouts, pages, loading, error
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── (routes added per milestone)
│   │
│   ├── components/   # Shared reusable UI (shadcn/ui + custom)
│   │   ├── ui/       # shadcn/ui generated components
│   │   ├── layout/   # Sidebar, Header, Nav
│   │   ├── forms/    # Form primitives
│   │   ├── feedback/ # Loading, empty, error states
│   │   └── data/     # Tables, pagination
│   │
│   ├── features/     # Domain feature modules (one per bounded context)
│   │   ├── auth/
│   │   ├── community/
│   │   ├── activity/
│   │   ├── competition/
│   │   ├── venue/
│   │   ├── team/
│   │   ├── messaging/
│   │   ├── notifications/
│   │   ├── profile/
│   │   ├── payments/
│   │   ├── analytics/
│   │   ├── eos/
│   │   └── admin/
│   │
│   ├── lib/          # Pure utilities (API client, date, money, cn)
│   ├── hooks/        # Shared React hooks
│   ├── stores/       # Zustand global UI state
│   └── types/        # Global TypeScript types (mirror backend DTOs)
│
├── public/           # Static assets
├── package.json
├── tsconfig.json
├── tailwind.config.ts
├── next.config.ts
├── .eslintrc.json
└── .prettierrc
```

## Development

```bash
npm install
npm run dev      # http://localhost:3000

npm run lint     # ESLint
npm run type-check  # TypeScript (no emit)
npm run format   # Prettier
npm run test     # Vitest
npm run build    # Production build
```

## Conventions

- **Strict TypeScript** — no `any`.
- **TanStack Query** for all server state — never raw fetch in components.
- **react-hook-form + zod** for all forms — validation matches backend schemas.
- **shadcn/ui** as component baseline — extend, don't fork generated files.
- **Feature-first** — business logic in `features/<domain>/`, generic UI in `components/`.
- All Tailwind classes composed via `cn()` (clsx + tailwind-merge).
