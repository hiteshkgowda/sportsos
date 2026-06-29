"""
Officiating application layer.

Commands:
  SetOfficialAvailability, SetOfficialQualifications,
  OfferAssignment, AcceptAssignment, DeclineAssignment,
  FulfilAssignment, MarkOfficialNoShow.

Queries:
  GetOfficialAvailability, ListAvailableOfficials,
  GetAssignment, ListOfficialAssignments.

Ports defined here:
  OfficialMatchingPort — interface for matching officials to fixtures
                         (may later be AI-assisted by EOS).
"""
