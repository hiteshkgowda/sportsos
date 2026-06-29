# infrastructure/events/

**Owner:** Backend / Architecture
**Purpose:** Concrete EventBus implementations.

## Files

| File | Purpose |
|------|---------|
| `in_process_bus.py` | `InProcessEventBus` — synchronous in-process dispatcher. Satisfies the `EventBus` Protocol. Used in all environments until the broker-backed implementation is needed (ADR-0002). |

## Upgrade path (ADR-0002)

The `InProcessEventBus` dispatches events synchronously in the same async task as the publisher. To upgrade to a broker-backed bus:

1. Implement `BrokerEventBus` in `infrastructure/events/broker_bus.py`.
2. Swap the `event_bus` provider in `app/container.py`.
3. No domain or application code changes needed — all callers depend on the `EventBus` Protocol.

The broker-backed bus will publish `IntegrationEvent` envelopes (from `app/shared/events/envelope.py`) to Redis Streams or a message broker.

## Consumer model (future)

Consumers (cross-context reaction handlers) run as Celery tasks or dedicated async workers that read from the broker. They subscribe by event type and are idempotent on `event_id`.
