"""
End-to-end tests — full stack via HTTP.

Test complete API flows against a running FastAPI server:
  - Authentication → authorization → business operation → response.
  - Cross-context flows (e.g., register → pay → confirm).
  - Saga compensation paths (e.g., payment failure releases slot).

Run against a test server started by conftest.py.
"""
