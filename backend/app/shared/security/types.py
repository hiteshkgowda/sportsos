"""
RBAC type definitions — the (Capability × Scope × Role) triad.

These types are the vocabulary of authorization across the entire platform.
They carry no enforcement logic — enforcement is implemented in
infrastructure/security/ and injected via the AuthzChecker port.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Protocol


class ScopeType(StrEnum):
    """The kinds of scope in SportsOS (capability-map.md §8)."""

    COMMUNITY = "community"
    CLUB = "club"
    TEAM = "team"
    VENUE = "venue"
    PLATFORM = "platform"


@dataclass(frozen=True)
class ScopeRef:
    """A reference to a specific scope instance."""

    scope_type: ScopeType
    scope_id: str  # The aggregate ID of the Community/Club/Venue/Team, or "platform"

    @classmethod
    def platform(cls) -> "ScopeRef":
        return cls(scope_type=ScopeType.PLATFORM, scope_id="platform")

    def __str__(self) -> str:
        return f"{self.scope_type}:{self.scope_id}"


@dataclass(frozen=True)
class Permission:
    """
    A leaf capability that can be granted to a Role.

    Convention: "<domain>:<action>"
    Examples: "activity:run_event", "payments:collect_payment",
              "community:manage_membership", "administration:monitor_platform"
    """

    value: str

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class RoleRef:
    """A Role held by an actor in a specific scope."""

    role_name: str
    scope: ScopeRef


@dataclass
class ActorContext:
    """
    The authenticated actor and all their Role grants.

    Constructed by the interfaces layer after validating the JWT token.
    Passed into every application-layer handler.
    Every command/query handler receives an ActorContext and uses
    AuthzChecker to validate (Capability × Scope × Role).

    correlation_id: propagated from the request; stamped on all events
                    and logs produced during this request.
    """

    actor_id: str
    roles: list[RoleRef] = field(default_factory=list)
    correlation_id: str | None = None

    def has_role(self, role_name: str, scope: ScopeRef) -> bool:
        """Quick check — does this actor hold a specific role in a scope?"""
        return any(r.role_name == role_name and r.scope == scope for r in self.roles)


class AuthzChecker(Protocol):
    """
    Authorization check protocol.

    The infrastructure layer provides a concrete implementation that
    evaluates the (Capability × Scope × Role) triad against the
    configured role-permission grants.

    Usage in application handlers:
        async def handle(self, cmd: RunEvent, actor: ActorContext) -> None:
            await self._authz.require(
                actor=actor,
                permission=Permission("activity:run_event"),
                scope=ScopeRef(ScopeType.COMMUNITY, cmd.community_id),
            )
            # ... proceed with the command
    """

    async def require(
        self,
        actor: ActorContext,
        permission: Permission,
        scope: ScopeRef,
    ) -> None:
        """
        Raise ForbiddenError if the actor does not hold a Role granting
        the permission in the given scope. Raise UnauthorizedError if
        the actor is not authenticated.
        """
        ...

    async def can(
        self,
        actor: ActorContext,
        permission: Permission,
        scope: ScopeRef,
    ) -> bool:
        """Return True if the actor has the permission; False otherwise."""
        ...
