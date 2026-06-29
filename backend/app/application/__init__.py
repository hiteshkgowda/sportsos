"""
Application layer — orchestrates the domain.

Sits between the domain (inner) and infrastructure/interfaces (outer).
Contains use cases expressed as Commands and Queries, Application Services
that coordinate aggregates, and Ports (interfaces) the application layer
needs from the outside world (which infrastructure/ implements).

Subdivided by bounded context (mirrors domain/):
  identity/, community/, activity/, competition/, venue/,
  officiating/, payments/, communication/, notifications/,
  discovery/, reputation/, analytics/, eos/, administration/.

Per bounded context, this layer contains:
  commands.py  — Command objects (write-side: CreateCommunity, etc.)
  queries.py   — Query objects (read-side: GetCommunity, ListEvents, etc.)
  handlers.py  — Command handlers and query handlers.
  ports.py     — Application-level ports (e.g., PaymentPort, EmailPort).
  sagas.py     — Long-running process managers (event-storming.md §5).
  dto.py       — Data Transfer Objects (Pydantic v2 models for I/O).

Application layer rules:
  - Depends on domain/ only. Never imports infrastructure/.
  - Uses ports (interfaces) for external needs; infrastructure implements them.
  - Transactions are application-layer concerns, not domain-layer ones.
  - Every command/query is type-annotated and validated with Pydantic v2.
"""
