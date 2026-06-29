"""
Event backbone adapter.

Milestone 1.x: In-process event dispatcher (synchronous dispatch
within the modular monolith — fast, simple, zero infrastructure).

Future (Cloud stage, architecture.md §10): swap the dispatcher
implementation to a broker-backed adapter (e.g., Redis Streams,
RabbitMQ, or Kafka) WITHOUT changing any module code.
The swap is an adapter change; all modules publish/subscribe
through the EventBus port defined in shared/events/.

Contents:
  dispatcher.py  — In-process EventBus implementation.
  registry.py    — Maps event types to subscriber handlers.
  middleware.py  — Cross-cutting concerns on event dispatch
                   (logging, correlation propagation, error handling).
  dead_letter.py — Dead-letter queue (in-process: logs + alerts;
                   broker-backed: DLQ topic).
"""
