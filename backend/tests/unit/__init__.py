"""
Unit tests — pure logic, no I/O.

Test the domain and application layers in isolation:
  - Domain entities and aggregates with faked repositories.
  - Value object invariants.
  - Domain event structure and envelope.
  - Application command/query handlers with stubbed ports.
  - Saga state machines with synthetic events.

No database, no network, no file system. Should run in milliseconds.
"""
