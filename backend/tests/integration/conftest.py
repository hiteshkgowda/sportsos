"""
Integration test fixtures.

Integration tests:
  - Test infrastructure adapters against real external services.
  - Require running Postgres (port 5433) and Redis (port 6379).
  - Use the test database (sportsos_test) — never the development database.
  - Each test runs in a transaction that is rolled back at the end.

Marked with @pytest.mark.integration
Run with: pytest -m integration

Start dependencies:
  docker compose -f infrastructure/docker/docker-compose.dev.yml up -d
"""

from __future__ import annotations