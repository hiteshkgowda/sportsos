# SportsOS

**The AI-native Operating System for Community Sport.**

SportsOS is a Domain-Driven Modular Monolith with an Event-Driven backbone and AI co-pilot layer. It is designed to run every operation a community sport ecosystem needs — from player registration to tournament management to venue booking — while keeping operators in full control.

---

## Architecture at a glance

| Concern | Decision |
|---------|----------|
| Structure | Modular Monolith → extract services when justified (ADR-0001) |
| Communication | In-process event bus → broker-ready (ADR-0002) |
| Multi-tenancy | Logical isolation by Scope (Community / Club / Team / Venue / Platform) (ADR-0003) |
| Internals | Hexagonal / Clean — Ports & Adapters (ADR-0004) |
| Data access | CQRS-ready — read models separate from write paths (ADR-0005) |
| AI | EOS is a constrained observer-principal — never owns invariants (ADR-0006) |
| Transactions | Sagas with compensation, not distributed transactions (ADR-0007) |

See `docs/architecture.md` and `docs/adr/` for the full decision log.

---

## Repository structure

```
sportsos/
├── .github/                     # GitHub configuration
│   ├── ISSUE_TEMPLATE/          # Bug report, feature request, question templates
│   ├── workflows/               # CI/CD workflows (populated per milestone)
│   ├── PULL_REQUEST_TEMPLATE.md # Domain + engineering checklists
│   └── CODEOWNERS               # Per-context code ownership
│
├── docs/                        # Milestone 0 architecture documents
│   ├── prd.md                   # Product Requirements Document
│   ├── domain-model.md          # DDD domain model (entities, aggregates, events)
│   ├── capability-map.md        # Functional capability model
│   ├── event-storming.md        # Business flows, sagas, event contracts
│   ├── architecture.md          # Platform architecture
│   └── adr/                     # Architectural Decision Records (0001–0007)
│
├── backend/                     # Python / FastAPI application
│   ├── app/
│   │   ├── domain/              # Pure domain layer (no framework imports)
│   │   │   ├── identity/        # User, Member, Credential aggregates
│   │   │   ├── community/       # Community, Club aggregates
│   │   │   ├── activity/        # Event, Registration aggregates
│   │   │   ├── competition/     # Tournament, Fixture, Standings aggregates
│   │   │   ├── venue/           # Venue, BookingSlot aggregates
│   │   │   ├── officiating/     # Official, Appointment aggregates
│   │   │   ├── payments/        # Payment, Refund, Invoice aggregates
│   │   │   ├── communication/   # Channel, Message aggregates
│   │   │   ├── notifications/   # Notification, Preference aggregates
│   │   │   ├── discovery/       # Search, Recommendation (read side)
│   │   │   ├── reputation/      # ReputationProfile, Badge aggregates
│   │   │   ├── analytics/       # Analytics read models
│   │   │   ├── eos/             # AI action audit aggregates
│   │   │   └── administration/  # PlatformConfig, AuditLog aggregates
│   │   │
│   │   ├── application/         # Use cases (commands, queries, sagas)
│   │   │   └── <mirrors domain structure>
│   │   │
│   │   ├── infrastructure/      # Adapters implementing ports
│   │   │   ├── persistence/     # SQLAlchemy repositories
│   │   │   ├── events/          # Event bus implementation
│   │   │   ├── cache/           # Redis adapter
│   │   │   └── external/        # ACL for Stripe, Twilio, SendGrid, etc.
│   │   │
│   │   ├── interfaces/          # Transport layer (FastAPI, WebSocket)
│   │   │   ├── http/            # REST endpoints per bounded context
│   │   │   └── websocket/       # Real-time handlers
│   │   │
│   │   └── shared/              # Shared kernel (no business logic)
│   │       ├── domain/          # Entity, AggregateRoot, ValueObject, DomainEvent
│   │       ├── events/          # EventBus protocol, IntegrationEvent envelope
│   │       ├── security/        # ScopeRef, ActorContext, AuthzChecker protocol
│   │       ├── config/          # Pydantic settings
│   │       ├── logging/         # structlog setup
│   │       └── exceptions/      # Exception hierarchy
│   │
│   ├── tests/
│   │   ├── unit/                # Pure domain logic tests (no I/O)
│   │   ├── integration/         # Tests with real DB/Redis
│   │   └── e2e/                 # Full API flow tests
│   │
│   ├── alembic/                 # Database migrations
│   ├── pyproject.toml           # Deps + Ruff + Mypy + Pytest config
│   └── README.md
│
├── frontend/                    # Next.js 15 / TypeScript / Tailwind application
│   ├── src/
│   │   ├── app/                 # Next.js App Router (layouts, pages)
│   │   ├── components/          # Shared UI (shadcn/ui base + layout + forms + data)
│   │   ├── features/            # Domain feature modules (one per bounded context)
│   │   │   ├── auth/
│   │   │   ├── community/
│   │   │   ├── activity/
│   │   │   ├── competition/
│   │   │   ├── venue/
│   │   │   ├── team/
│   │   │   ├── messaging/
│   │   │   ├── notifications/
│   │   │   ├── profile/
│   │   │   ├── payments/
│   │   │   ├── analytics/
│   │   │   ├── eos/
│   │   │   └── admin/
│   │   ├── lib/                 # Utilities (API client, date, money, cn)
│   │   ├── hooks/               # Shared React hooks
│   │   ├── stores/              # Zustand global state
│   │   └── types/               # TypeScript types (mirror backend DTOs)
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   └── next.config.ts
│
├── infrastructure/              # Infrastructure configuration
│   ├── docker/
│   │   ├── docker-compose.yml       # Full production-like stack
│   │   └── docker-compose.dev.yml   # Dev dependencies only
│   ├── terraform/                   # IaC for cloud (Scale phase)
│   └── monitoring/                  # Prometheus, Grafana, OTel config
│
├── agents/                      # AI agent implementations (EOS layer)
│   └── eos/                     # Sports Intelligence agent (LangGraph)
│
├── shared/                      # Cross-language contracts
│   └── types/                   # Language-agnostic type definitions
│
├── scripts/                     # Developer and operational scripts
├── tools/                       # Internal tooling and code generators
├── benchmark/                   # Performance benchmarks
│
├── tests/                       # Cross-service E2E and contract tests
│   ├── e2e/                     # Playwright browser tests
│   ├── contract/                # API contract tests
│   └── smoke/                   # Deployment smoke tests
│
├── .editorconfig
├── .gitattributes
├── .gitignore
├── .env.example
├── .pre-commit-config.yaml
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
├── SECURITY.md
└── README.md                    # This file
```

---

## Quick start (development)

```bash
# 1. Clone and enter the repo
git clone <repo-url> sportsos && cd sportsos

# 2. Start infrastructure dependencies
docker compose -f infrastructure/docker/docker-compose.dev.yml up -d

# 3. Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload  # http://localhost:8000

# 4. Frontend (new terminal)
cd frontend
npm install
npm run dev  # http://localhost:3000
```

See `backend/README.md` and `frontend/README.md` for detailed development guides.

---

## Documentation

All architecture decisions were made before writing code. Read them in order:

1. `docs/prd.md` — What we are building and why (personas, journeys, requirements)
2. `docs/domain-model.md` — The business domain in precise DDD terms
3. `docs/capability-map.md` — Functional capabilities and maturity roadmap
4. `docs/event-storming.md` — Business flows, event contracts, saga paths
5. `docs/architecture.md` — Platform architecture, principles, trade-offs
6. `docs/adr/` — 7 recorded architectural decisions

**All contributors must read the five documents before opening a PR.** See `CONTRIBUTING.md`.

---

## Bounded contexts

14 bounded contexts, each owning its domain, its data, and its invariants:

| Context | Owns | Key aggregate |
|---------|------|---------------|
| identity | Users, credentials, RBAC | `Member` |
| community | Communities, clubs | `Community` |
| activity | Events, registrations | `SportEvent` |
| competition | Tournaments, fixtures, standings | `Tournament` |
| venue | Venues, availability, booking | `Venue` |
| officiating | Officials, appointments | `Official` |
| payments | Payments, refunds, invoices | `Payment` |
| communication | Channels, messages | `Channel` |
| notifications | Delivery, preferences | `Notification` |
| discovery | Search, recommendations | (read model) |
| reputation | Profiles, badges, history | `ReputationProfile` |
| analytics | Dashboards, reports | (read model) |
| eos | AI actions, observation | `AIAction` |
| administration | Platform config, audit | `PlatformConfig` |

---

## License

MIT — see `LICENSE`.
