"""
Identity application layer.

Commands (write-side use cases):
  RegisterUser, VerifyContact, CompleteProfile,
  GrantRole, RevokeRole, SuspendUser, DeactivateUser.

Queries (read-side use cases):
  GetUserProfile, GetUserRoles, CheckPermission.

Sagas: none for identity (operations are synchronous or simple events).

Ports defined here:
  IdentityVerificationPort — sends verification email/SMS.
  SessionPort              — creates/validates/revokes sessions.
"""
