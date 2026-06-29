"""
Application DI container — dependency-injector DeclarativeContainer.

Provides infrastructure resources to the application and interface layers.
No business services are wired here (Milestone 1.1.2 scope).

Design decisions:
  - dependency-injector was chosen over manual factory functions because:
    (a) declarative wiring makes dependency graphs explicit and auditable;
    (b) Resource providers give clean async startup/shutdown semantics;
    (c) container.override() makes unit testing infrastructure trivial.
  - Settings are injected into the container once at startup via
    container.config.from_pydantic(settings). All providers read config
    rather than importing get_settings() — this allows test overrides.
  - The container is attached to app.state.container in main.py so that
    FastAPI endpoints can resolve dependencies via container.wire().

Wiring:
  container.wire(modules=[...]) links provider attributes to
  @inject-decorated functions. Only add modules that need DI injection
  (primarily interfaces/http/ handlers). Domain and application layers
  receive dependencies through constructor injection, not container.wire().
"""

from __future__ import annotations

from dependency_injector import containers, providers
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.infrastructure.cache.redis_client import build_redis_client, redis_pool_resource
from app.infrastructure.events.in_process_bus import InProcessEventBus
from app.infrastructure.persistence.database import build_session_factory, engine_resource
from app.shared.config.settings import Settings


class Container(containers.DeclarativeContainer):
    """
    Application-level DI container.

    Lifecycle:
      startup  → Container() → config.from_pydantic(settings) → init_resources()
      request  → session provider creates a scoped AsyncSession per request
      shutdown → shutdown_resources() disposes engine and Redis pool
    """

    wiring_config = containers.WiringConfiguration(
        modules=[
            "app.interfaces.http.health",
        ],
    )

    # ---------------------------------------------------------------------------
    # Configuration — populated from Settings at startup
    # ---------------------------------------------------------------------------
    config = providers.Configuration()

    # ---------------------------------------------------------------------------
    # Settings — the singleton settings object
    # ---------------------------------------------------------------------------
    settings = providers.Singleton(Settings)

    # ---------------------------------------------------------------------------
    # Database — async SQLAlchemy engine (Resource: started/stopped with app)
    # ---------------------------------------------------------------------------
    db_engine = providers.Resource(
        engine_resource,
        settings=settings,
    )

    # Session factory — created once from the engine; produces per-request sessions
    db_session_factory: providers.Singleton[async_sessionmaker[AsyncSession]] = (
        providers.Singleton(
            build_session_factory,
            engine=db_engine,
        )
    )

    # ---------------------------------------------------------------------------
    # Redis — connection pool (Resource: started/stopped with app)
    # ---------------------------------------------------------------------------
    redis_pool = providers.Resource(
        redis_pool_resource,
        settings=settings,
    )

    redis_client = providers.Singleton(
        build_redis_client,
        pool=redis_pool,
    )

    # ---------------------------------------------------------------------------
    # Event bus — in-process implementation (Singleton for the app lifetime)
    # ---------------------------------------------------------------------------
    event_bus = providers.Singleton(InProcessEventBus)
