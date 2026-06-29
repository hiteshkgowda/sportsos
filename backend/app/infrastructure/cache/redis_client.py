"""
Redis connection pool and client factory.

The pool is a long-lived resource managed by the DI container.
Individual commands use a context-managed connection from the pool.

Usage in application code (injected via DI):
    async with redis.client() as r:
        await r.set("key", "value", ex=300)
        value = await r.get("key")

Key namespacing convention: <context>:<aggregate_type>:<id>:<field>
  Examples:
    community:read_model:abc-123:summary
    identity:session:user-id:token
    activity:registration_count:event-id
"""

from __future__ import annotations

from collections.abc import AsyncGenerator

import structlog
from redis.asyncio import ConnectionPool, Redis
from redis.asyncio.client import Redis as RedisClient

from app.shared.config.settings import Settings

log = structlog.get_logger(__name__)


def build_redis_pool(settings: Settings) -> ConnectionPool:
    """Create a Redis connection pool from application settings."""
    pool = ConnectionPool.from_url(
        url=settings.redis_url,
        max_connections=settings.redis_max_connections,
        decode_responses=True,
        socket_timeout=5.0,
        socket_connect_timeout=5.0,
        retry_on_timeout=True,
    )
    log.info("redis_pool_created", max_connections=settings.redis_max_connections)
    return pool


async def redis_pool_resource(
    settings: Settings,
) -> AsyncGenerator[ConnectionPool, None]:
    """
    Async generator resource for dependency-injector.
    Yields the pool at startup and closes it at shutdown.
    """
    pool = build_redis_pool(settings)
    try:
        yield pool
    finally:
        await pool.aclose()
        log.info("redis_pool_closed")


def build_redis_client(pool: ConnectionPool) -> RedisClient:
    """Create a Redis client bound to the shared connection pool."""
    return Redis(connection_pool=pool)


async def ping_redis(client: RedisClient) -> bool:
    """Health check — returns True if Redis responds to PING."""
    try:
        return bool(await client.ping())
    except Exception:
        return False
