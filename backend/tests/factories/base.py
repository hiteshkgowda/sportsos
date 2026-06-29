"""
Base factory classes for factory-boy.

Pattern:
  - DomainFactory builds pure domain objects (no DB).
  - ORMFactory builds SQLAlchemy model instances (used in integration tests).

Usage:
    from tests.factories.identity import MemberFactory

    # Build in-memory (no DB):
    member = MemberFactory.build()

    # Create in DB (integration tests only — requires db_session fixture):
    member = await MemberFactory.create_async(session=db_session)
"""

from __future__ import annotations

import uuid

import factory
from factory import base


class BaseDomainFactory(factory.Factory):
    """
    Base for factories that produce pure domain objects.
    Does not require a database session.
    """

    class Meta:
        abstract = True

    @classmethod
    def _generate_id(cls) -> str:
        return str(uuid.uuid4())


class BaseORMFactory(factory.alchemy.SQLAlchemyModelFactory):
    """
    Base for factories that produce SQLAlchemy model instances.
    Used in integration tests; requires a session.

    Subclass and set:
        class Meta:
            model = MyModel
            sqlalchemy_session_persistence = "commit"
    """

    class Meta:
        abstract = True
        sqlalchemy_session = None  # set per test via factory.Meta.sqlalchemy_session
