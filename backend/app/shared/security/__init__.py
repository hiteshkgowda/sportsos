"""
Security primitives — RBAC foundation.

Implements the (Capability × Scope × Role) authorization triad
from capability-map.md §7 and architecture.md §8.

Types defined here:
  ScopeType    — Enum of valid scope kinds (Community, Club, Venue, Platform).
  ScopeRef     — A typed reference to a specific scope instance.
  Permission   — A named capability leaf (e.g., "activity:run_event").
  RoleRef      — A Role held by an actor in a specific scope.
  ActorContext — The authenticated actor + all their Role grants; the
                 object passed into every application-layer handler.
  AuthzChecker — Protocol for the authorization check service.
                 Infrastructure implements this; application uses it.

Authorization rule (from capability-map.md §7):
  An action is allowed if and only if:
    actor holds a Role in the relevant Scope
    AND that Role grants the required Permission (Capability leaf).
  Grants never leak across scopes.
"""

from app.shared.security.types import (
    ActorContext,
    AuthzChecker,
    Permission,
    RoleRef,
    ScopeRef,
    ScopeType,
)

__all__ = [
    "ScopeType",
    "ScopeRef",
    "Permission",
    "RoleRef",
    "ActorContext",
    "AuthzChecker",
]
