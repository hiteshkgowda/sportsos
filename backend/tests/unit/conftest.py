"""
Unit test fixtures.

Unit tests:
  - Test pure domain and application logic only.
  - NO database, NO Redis, NO external services.
  - Use fakes or mocks for all infrastructure ports.
  - Must be fast (< 50ms per test) and require no docker services.

Marked with @pytest.mark.unit — run with: pytest -m unit
"""

from __future__ import annotations