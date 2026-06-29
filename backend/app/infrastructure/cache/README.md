# infrastructure/cache/

**Owner:** Backend
**Purpose:** Redis client and cache adapter.

## Files

| File | Purpose |
|------|---------|
| `redis_client.py` | Connection pool factory, async generator resource for DI, `ping_redis()` health check helper. |

## Uses of Redis in SportsOS

| Use | Key pattern | TTL |
|-----|------------|-----|
| Read model cache | `<context>:read_model:<id>:<field>` | 5 min (settings.redis_cache_ttl_seconds) |
| Session tokens | `identity:session:<user_id>` | JWT expiry |
| Rate limiting | `ratelimit:<ip>:<route>` | Window (60s) |
| Distributed locks | `lock:<resource>:<id>` | Operation timeout |
| Celery broker | Redis DB 1 | Per task |
| Celery results | Redis DB 2 | 24 hours |

## Rules

- Use the Redis client from the DI container — never create a new connection pool in application code.
- Key namespacing must follow the `<context>:<aggregate_type>:<id>:<field>` convention.
- Always set an expiry (`ex=`) on cached values — unbounded keys are a reliability risk.
- Cache writes happen in the infrastructure layer (repositories), never in the domain.
