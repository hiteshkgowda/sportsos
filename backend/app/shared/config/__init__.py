"""
Application configuration — Pydantic BaseSettings.

All configuration is sourced from environment variables (master standard).
Never use hard-coded values; never commit real secrets.

Settings are organized by concern and loaded once at startup.
Accessible via dependency injection in the application layer.
"""

from app.shared.config.settings import Settings, get_settings

__all__ = ["Settings", "get_settings"]
