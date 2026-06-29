# Contributing to SportsOS

Thank you for your interest in contributing. SportsOS is a production-grade platform and every contribution must meet a high engineering bar.

## Before you contribute

Read these documents in order — they are the foundation every contributor works from:

1. [docs/prd.md](docs/prd.md) — what we're building and why
2. [docs/domain-model.md](docs/domain-model.md) — the Ubiquitous Language and invariants
3. [docs/capability-map.md](docs/capability-map.md) — capabilities and RBAC
4. [docs/event-storming.md](docs/event-storming.md) — how the business behaves
5. [docs/architecture.md](docs/architecture.md) — the platform shape and ADRs

If a change contradicts these documents, the documents win — unless you are proposing an ADR update.

## Development setup

```bash
# Clone
git clone https://github.com/sportsos/sportsos.git
cd sportsos

# Copy environment
cp .env.example .env

# Start dependencies
docker compose -f infrastructure/docker/docker-compose.dev.yml up -d

# Backend
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install

# Frontend
cd ../frontend
npm install
```

## Branching

| Branch | Purpose |
|--------|---------|
| `master` | Production-ready code only. Protected. |
| `milestone/N.N.N` | Feature work for a specific milestone. |
| `fix/short-description` | Bug fixes. |
| `chore/short-description` | Tooling, docs, config. |

Branch from `master`. Never commit directly to `master`.

## Commit messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <short summary>

[optional body]

[optional footer: Closes #123]
```

Types: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `ci`, `perf`.

Scopes follow the bounded context names from the Domain Model: `identity`, `community`, `activity`, `competition`, `venue`, `officiating`, `payments`, `communication`, `notifications`, `discovery`, `reputation`, `analytics`, `eos`, `administration`.

## Code standards

### Python (backend)

- Type hints on every function signature — no exceptions.
- Small functions with one clear responsibility.
- No magic numbers — named constants or config.
- Structured logging with context (correlation ID, scope, actor).
- Pydantic v2 for all data validation at boundaries.
- Every new piece of logic has a unit test.
- Integration tests for anything that touches a real dependency.

Run before pushing:
```bash
cd backend
ruff check . --fix
ruff format .
mypy app/
pytest tests/ -v
```

### TypeScript (frontend)

- Strict TypeScript — no `any`.
- React components are small and focused.
- TanStack Query for all server state.
- shadcn/ui for components — extend, don't fork.

Run before pushing:
```bash
cd frontend
npm run lint
npm run type-check
npm run test
```

## Pull requests

- One PR per milestone or logical unit — not a grab-bag.
- Fill out the PR template completely.
- All CI checks must pass before review.
- At least one approval from a codeowner (see [CODEOWNERS](.github/CODEOWNERS)).
- Squash-merge only.

## Architecture decisions

If a PR introduces a decision that affects architecture boundaries, module ownership, or the event backbone, it needs a new ADR in `docs/adr/`. ADRs are immutable once accepted; a later decision creates a new ADR, never edits the old one.

## Reporting issues

Use the GitHub issue templates:
- [Bug Report](.github/ISSUE_TEMPLATE/bug_report.md)
- [Feature Request](.github/ISSUE_TEMPLATE/feature_request.md)
- [Question](.github/ISSUE_TEMPLATE/question.md)

## Security vulnerabilities

**Do not file a public issue for security vulnerabilities.** See [SECURITY.md](SECURITY.md) for the responsible disclosure process.

## Code of conduct

All contributors are expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md).
