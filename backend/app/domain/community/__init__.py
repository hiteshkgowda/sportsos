"""
Community bounded context — domain layer.

Owns: Community, Club, Team, Membership, Invitation, Roster.

Key aggregates (domain-model.md §3.2–3.5):
  Community — aggregate root. Owns memberships, membership model,
              roles, and the community's Channel reference.
  Club      — aggregate root. Owns club roles, dues policy, team refs.
  Team      — aggregate root. Owns roster entries and team roles.
  Membership — entity within Community/Club aggregate.
  Invitation — entity within the context of its target aggregate.

Key domain events (domain-model.md §6):
  CommunityCreated, CommunityArchived, ClubFounded,
  TeamFormed, PlayerAddedToRoster, CaptainAppointed,
  MembershipActivated (PlayerJoinedCommunity), MembershipDeclined,
  MemberLeftCommunity, InvitationIssued, InvitationAccepted.

Invariants (domain-model.md §9.5–9):
  - At most one active Membership per User per Community/Club.
  - A Player appears at most once on a Roster.
  - Exactly one Captain per Team at any time.
  - Private Community joinable only via Invitation or accepted Request.

This package will contain:
  entities.py      — Community, Club, Team, Membership, Invitation entities.
  value_objects.py — MembershipStatus, Visibility, MembershipModel, etc.
  events.py        — Domain events for the community context.
  exceptions.py    — DuplicateMembership, InvalidTransition, etc.
  repository.py    — Repository ports for community aggregates.
  services.py      — Domain services (e.g., membership policy).
"""
