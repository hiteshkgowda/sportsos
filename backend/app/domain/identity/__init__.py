"""
Identity bounded context — domain layer.

Owns: User, Role grants, verification state, the authoritative identity
      of every actor on the platform.

Key aggregates (domain-model.md §3.1):
  User — aggregate root. Holds profile, sport preferences, roles held,
         reputation snapshot, and privacy settings.

Key domain events (domain-model.md §6):
  UserRegistered, UserVerified, UserSuspended, UserDeactivated,
  RoleGranted, RoleRevoked, ProfileCompleted.

Invariants (domain-model.md §9.1–3):
  - Identity is unique; no two accounts for the same human by design.
  - Verified status required before money/trust-bearing actions.
  - Actions are permitted only by the Role + Scope that grants them.

This package will contain:
  entities.py      — User entity and its value objects.
  events.py        — Domain events for the identity context.
  exceptions.py    — Domain exceptions (IdentityAlreadyExists, etc.).
  repository.py    — UserRepository port (interface).
  services.py      — Domain services (e.g., uniqueness check policy).
  value_objects.py — ContactDetail, VerificationStatus, etc.
"""
