"""
Backend test suite.

Structure mirrors the application source:
  unit/         — Pure domain and application logic tests. No I/O.
                  Fast, run on every commit.
  integration/  — Tests that touch real dependencies (Postgres, Redis).
                  Run in CI against a real test database.
  e2e/          — End-to-end API tests against a running server instance.
                  Run in CI on a full stack.

Testing standards (master engineering prompt):
  - Every feature must have unit tests.
  - Integration tests where a real dependency is touched.
  - Edge cases and failure scenarios must be covered.
  - No feature is complete without tests.
"""
