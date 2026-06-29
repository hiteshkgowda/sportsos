"""
Integration tests — real infrastructure.

Test the infrastructure adapters against real running services:
  - Repository implementations against a real PostgreSQL test database.
  - Event dispatcher integration.
  - Cache adapter against a real Redis instance.
  - External adapter stubs (payment, email) against sandboxed endpoints.

Test database: DATABASE_URL_TEST env var (separate from development DB).
Fixtures spin up and tear down test data using pytest-asyncio + SQLAlchemy.
"""
