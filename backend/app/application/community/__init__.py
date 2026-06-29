"""
Community application layer.

Commands:
  CreateCommunity, UpdateCommunity, ArchiveCommunity,
  RequestMembership, ApproveMembership, DeclineMembership,
  InviteMember, AcceptInvitation, DeclineInvitation,
  RemoveMember, GrantCommunityRole,
  CreateClub, FoundClub, DisbandClub,
  FormTeam, AddPlayerToRoster, RemovePlayerFromRoster,
  AppointCaptain, DisbandTeam.

Queries:
  GetCommunity, ListCommunities, GetMemberDirectory,
  GetClub, GetTeam, GetRoster.

Sagas:
  MembershipApprovalSaga — handles human-in-loop approval flow
                           (event-storming.md §5.5).
"""
