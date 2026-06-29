"""
Application settings — loaded from environment variables via Pydantic Settings.

All settings are documented in the root .env.example. Never hard-code values.
The singleton is accessed via get_settings() which is cached after first call.

Environment values:
  APP_ENV=development   — local dev; debug on, colored logs, relaxed validation
  APP_ENV=testing       — pytest runs; in-memory/test-DB URLs, faster bcrypt
  APP_ENV=production    — deployed; enforces non-default secrets, structured JSON logs

Security invariant: secret fields (APP_SECRET_KEY, JWT_SECRET_KEY) must not
be their placeholder defaults when APP_ENV=production. Startup will fail fast.
"""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        # Also read from OS environment (takes precedence over .env).
    )

    # ---------------------------------------------------------------------------
    # Application
    # ---------------------------------------------------------------------------
    app_env: Literal["development", "testing", "production"] = "development"
    app_name: str = "SportsOS"
    app_version: str = "0.1.0"
    app_debug: bool = False
    app_secret_key: str = Field(default="change-me-in-production-min-32-chars")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    # ---------------------------------------------------------------------------
    # API / server
    # ---------------------------------------------------------------------------
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_prefix: str = "/api/v1"
    api_cors_origins: list[str] = Field(default=["http://localhost:3000"])
    api_trusted_hosts: list[str] = Field(default=["localhost", "127.0.0.1"])
    api_workers: int = 1
    api_request_timeout_seconds: int = 30

    # ---------------------------------------------------------------------------
    # Database (PostgreSQL via asyncpg)
    # ---------------------------------------------------------------------------
    database_url: str = (
        "postgresql+asyncpg://sportsos:sportsos@localhost:5432/sportsos"
    )
    database_pool_size: int = 10
    database_max_overflow: int = 20
    database_pool_pre_ping: bool = True
    database_echo: bool = False

    # Test DB — used when APP_ENV=testing.
    database_test_url: str = (
        "postgresql+asyncpg://sportsos:sportsos@localhost:5433/sportsos_test"
    )

    # ---------------------------------------------------------------------------
    # Redis
    # ---------------------------------------------------------------------------
    redis_url: str = "redis://localhost:6379/0"
    redis_cache_ttl_seconds: int = 300
    redis_max_connections: int = 20
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # ---------------------------------------------------------------------------
    # Authentication (keys only — no auth logic here)
    # ---------------------------------------------------------------------------
    jwt_secret_key: str = Field(default="change-me-jwt-in-production-min-32-chars")
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 30

    # ---------------------------------------------------------------------------
    # External providers (credentials — placeholders safe; validated only when used)
    # ---------------------------------------------------------------------------
    payment_provider: str = "placeholder"
    stripe_secret_key: str = "placeholder"
    stripe_webhook_secret: str = "placeholder"

    email_provider: str = "placeholder"
    email_from_address: str = "noreply@sportsos.app"
    email_from_name: str = "SportsOS"
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_username: str = ""
    smtp_password: str = ""

    sms_provider: str = "placeholder"
    twilio_account_sid: str = "placeholder"
    twilio_auth_token: str = "placeholder"
    twilio_from_number: str = "placeholder"

    # ---------------------------------------------------------------------------
    # Storage
    # ---------------------------------------------------------------------------
    storage_provider: Literal["local", "s3"] = "local"
    storage_local_path: str = "/tmp/sportsos-media"
    aws_s3_bucket: str = "sportsos-media-dev"
    aws_s3_region: str = "us-east-1"
    aws_access_key_id: str = "placeholder"
    aws_secret_access_key: str = "placeholder"

    # ---------------------------------------------------------------------------
    # AI / LLM (feature-flagged — only loaded when EOS is enabled)
    # ---------------------------------------------------------------------------
    llm_provider: str = "placeholder"
    anthropic_api_key: str = "placeholder"
    openai_api_key: str = "placeholder"
    gemini_api_key: str = "placeholder"
    qdrant_url: str = "http://localhost:6333"

    # ---------------------------------------------------------------------------
    # Feature flags
    # ---------------------------------------------------------------------------
    feature_eos_enabled: bool = False
    feature_eos_autonomy_level: Literal["answer", "draft", "supervised"] = "answer"
    feature_payments_enabled: bool = False
    feature_websockets_enabled: bool = False

    # ---------------------------------------------------------------------------
    # Observability
    # ---------------------------------------------------------------------------
    sentry_dsn: str = ""
    prometheus_enabled: bool = False
    otel_exporter_endpoint: str = ""

    # ---------------------------------------------------------------------------
    # Multi-tenancy
    # ---------------------------------------------------------------------------
    platform_id: str = "platform"
    max_communities_per_platform: int = 10_000

    # ---------------------------------------------------------------------------
    # Validators
    # ---------------------------------------------------------------------------

    @field_validator("database_url", "database_test_url")
    @classmethod
    def database_url_must_use_asyncpg(cls, v: str) -> str:
        if not v.startswith("postgresql+asyncpg://"):
            raise ValueError(
                "Database URL must use the asyncpg driver "
                "(postgresql+asyncpg://...). Got: " + v
            )
        return v

    @model_validator(mode="after")
    def enforce_production_secrets(self) -> "Settings":
        if self.app_env == "production":
            placeholders = {
                "app_secret_key": "change-me-in-production-min-32-chars",
                "jwt_secret_key": "change-me-jwt-in-production-min-32-chars",
            }
            for field_name, placeholder in placeholders.items():
                if getattr(self, field_name) == placeholder:
                    raise ValueError(
                        f"{field_name.upper()} must be changed from its default "
                        "placeholder before running in production."
                    )
        return self

    # ---------------------------------------------------------------------------
    # Derived properties
    # ---------------------------------------------------------------------------

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"

    @property
    def is_testing(self) -> bool:
        return self.app_env == "testing"

    @property
    def effective_database_url(self) -> str:
        """Returns test DB URL when running tests, production URL otherwise."""
        return self.database_test_url if self.is_testing else self.database_url

    @property
    def log_as_json(self) -> bool:
        """True in production and CI — machine-parseable structured logs."""
        return self.is_production or os.getenv("CI", "") == "true"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the singleton Settings instance. Cached after first call.

    To override in tests:
        get_settings.cache_clear()
        monkeypatch.setenv("APP_ENV", "testing")
    """
    return Settings()
