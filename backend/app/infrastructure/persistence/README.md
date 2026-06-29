# infrastructure/persistence/

**Owner:** Backend / Architecture
**Purpose:** SQLAlchemy 2.x async persistence adapters — the concrete implementation of the Repository ports defined in each bounded context's application layer.

## Files

| File | Purpose |
|------|---------|
| `base.py` | `Base` — the single SQLAlchemy `DeclarativeBase` shared by all ORM models. All models inherit from this. |
| `database.py` | Engine factory (`build_engine`), session factory (`build_session_factory`), async generator resource for DI. |

## ORM model placement

ORM models for each bounded context live alongside the domain, not here:

```
app/infrastructure/persistence/
├── base.py                  ← shared Base (this package)
├── database.py              ← engine + session factory
│
├── identity/                ← added per milestone
│   ├── user_model.py        ← ORM model for users table
│   └── member_repository.py ← concrete MemberRepository
│
├── community/
│   └── ...
└── ...
```

## Rules

- **Never** put business logic in ORM models — they are persistence artifacts.
- **Always** use explicit `joinedload` / `selectinload` — lazy loading is configured with `lazy="raise"` on all relationships.
- **Always** apply scope filtering in repository methods — never return records outside the requesting actor's scope.
- Repositories implement the Port interfaces defined in `app/application/<context>/ports/`.
- Transactions are managed by the repository; endpoints and use cases never call `session.commit()` directly.
