"""
SQLAlchemy async engine and session factory.

The engine is a long-lived resource — created once at startup and disposed
at shutdown via the DI container's resource lifecycle.

Session usage pattern (via DI):
  The DI container provides an async_sessionmaker. Each request gets one
  AsyncSession via FastAPI's Depends(). The session is committed (or rolled
  back) by the repository, not the endpoint. Endpoints never call commit()
  directly.

N+1 guard:
  All queries must use explicit joinedload/selectinload. Lazy loading is
  disabled (lazy="raise") on all relationships to surface N+1 bugs at
  development time rather than in production.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator

import structlog
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.shared.config.settings import Settings

log = structlog.get_logger(__name__)


def build_engine(settings: Settings) -> AsyncEngine:
    """
    Create the SQLAlchemy async engine from application settings.
    Called once at startup by the DI container.
    """
    engine = create_async_engine(
        url=settings.effective_database_url,
        pool_size=settings.database_pool_size,
        max_overflow=settings.database_max_overflow,
        pool_pre_ping=settings.database_pool_pre_ping,
        echo=settings.database_echo,
        # JSON serialization is handled by the ORM models, not the driver.
        json_serializer=None,
        json_deserializer=None,
    )
    log.info(
        "db_engine_created",
        pool_size=settings.database_pool_size,
        max_overflow=settings.database_max_overflow,
    )
    return engine


def build_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """
    Create the session factory bound to the given engine.
    expire_on_commit=False: objects remain usable after commit (important in
    async code where lazy loading after commit would deadlock).
    """
    return async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )


async def engine_resource(
    settings: Settings,
) -> AsyncGenerator[AsyncEngine, None]:
    """
    Async generator resource for dependency-injector.
    Yields the engine at startup and disposes it at shutdown.
    """
    engine = build_engine(settings)
    try:
        yield engine
    finally:
        await engine.dispose()
        log.info("db_engine_disposed")


async def get_db_session(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency for injecting a per-request database session.

    Usage in route functions (wired via DI container):
        async def my_route(session: AsyncSession = Depends(container.db_session)):
            ...
    """
    async with session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
