"""
Root Pytest configuration and shared fixtures.

Fixture scoping strategy:
  session-scoped  — expensive one-time setup: test DB engine, settings.
  function-scoped — reset between tests: DB session (rolls back), event bus.

Environment override:
  All tests run with APP_ENV=testing automatically. The test DB URL
  (database_test_url) is used instead of the development DB.

Async:
  asyncio_mode = "auto" in pyproject.toml — all test functions may be async.
  The event loop is session-scoped via pytest-asyncio.

Adding context-specific fixtures:
  Place them in tests/unit/<context>/conftest.py or
  tests/integration/<context>/conftest.py — they are auto-discovered.
"""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Force test environment before any app code is imported.
os.environ.setdefault("APP_ENV", "testing")
os.environ.setdefault("APP_DEBUG", "true")
os.environ.setdefault("APP_SECRET_KEY", "test-secret-key-at-least-32-characters-long")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-key-at-least-32-characters-long")

from app.infrastructure.events.in_process_bus import InProcessEventBus  # noqa: E402
from app.main import create_app  # noqa: E402
from app.shared.config.settings import Settings, get_settings  # noqa: E402
from app.shared.security.types import ActorContext, RoleRef, ScopeRef, ScopeType  # noqa: E402


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Application settings for the test session."""
    get_settings.cache_clear()
    return get_settings()


# ---------------------------------------------------------------------------
# FastAPI test client
# ---------------------------------------------------------------------------


@pytest_asyncio.fixture
async def app_client() -> AsyncGenerator[AsyncClient, None]:
    """
    Async HTTP test client backed by the real FastAPI application.
    Use for integration and e2e tests that exercise the full HTTP stack.
    """
    application = create_app()
    async with AsyncClient(
        transport=ASGITransport(app=application),
        base_url="http://testserver",
        headers={"X-Request-ID": "test-request-id"},
    ) as client:
        yield client


# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------


@pytest_asyncio.fixture(scope="session")
async def test_db_engine(settings: Settings):  # type: ignore[no-untyped-def]
    """
    Session-scoped async engine pointing at the test database.
    Creates all tables at the start of the test session and drops them after.
    Requires a running Postgres on the test DB URL (docker-compose.dev.yml
    provides postgres_test on port 5433).

    Marked with pytest.mark.integration — skipped in unit-only runs.
    """
    from app.infrastructure.persistence.base import Base

    engine = create_async_engine(
        settings.database_test_url,
        echo=False,
        pool_pre_ping=True,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(test_db_engine) -> AsyncGenerator[AsyncSession, None]:  # type: ignore[no-untyped-def]
    """
    Function-scoped session that rolls back after each test.
    Ensures test isolation without truncating tables between tests.
    """
    factory = async_sessionmaker(
        bind=test_db_engine,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    async with factory() as session:
        async with session.begin():
            yield session
            await session.rollback()


# ---------------------------------------------------------------------------
# Event bus
# ---------------------------------------------------------------------------


@pytest.fixture
def event_bus() -> InProcessEventBus:
    """Fresh in-process event bus for each test."""
    return InProcessEventBus()


# ---------------------------------------------------------------------------
# Actor contexts
# ---------------------------------------------------------------------------


@pytest.fixture
def platform_actor() -> ActorContext:
    """Platform Admin — highest privilege level."""
    return ActorContext(
        actor_id="test-platform-admin-id",
        roles=[
            RoleRef(
                role_name="platform_admin",
                scope=ScopeRef(scope_type=ScopeType.PLATFORM, scope_id="platform"),
            )
        ],
        correlation_id="test-correlation-id",
    )


@pytest.fixture
def community_organizer_actor() -> ActorContext:
    """Community Organizer — runs events within a community scope."""
    return ActorContext(
        actor_id="test-organizer-id",
        roles=[
            RoleRef(
                role_name="organizer",
                scope=ScopeRef(
                    scope_type=ScopeType.COMMUNITY,
                    scope_id="test-community-id",
                ),
            )
        ],
        correlation_id="test-correlation-id",
    )


@pytest.fixture
def player_actor() -> ActorContext:
    """Player — a registered user with no administrative roles."""
    return ActorContext(
        actor_id="test-player-id",
        roles=[],
        correlation_id="test-correlation-id",
    )
