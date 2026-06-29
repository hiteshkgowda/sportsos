"""
SQLAlchemy declarative base for all ORM models.

All bounded-context ORM models inherit from Base. This gives Alembic's
autogenerate a single metadata registry to compare against the live schema.

Naming conventions are set explicitly so Alembic can name constraints
deterministically — essential for generating reversible downgrade migrations.
"""

from __future__ import annotations

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# Explicit naming conventions for all constraints.
# Alembic uses these when auto-naming constraints in migrations.
NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """
    The single declarative base for all SportsOS ORM models.

    Rules for models that inherit from Base:
    - Every model has an explicit __tablename__ (snake_case, plural).
    - Every model has a UUID primary key column named 'id'.
    - created_at and updated_at are managed by the persistence layer.
    - Scope filtering (tenant isolation) is enforced at the repository level —
      never bypass it with raw queries.
    - Do not put business logic in ORM models. They are persistence artifacts.
    """

    metadata = MetaData(naming_convention=NAMING_CONVENTION)
