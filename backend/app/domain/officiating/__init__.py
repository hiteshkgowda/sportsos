"""
Officiating bounded context — domain layer.

Owns: Official availability/qualifications, Assignment.

Key aggregates (domain-model.md §3.13):
  Assignment — connects an Official (User) to a Fixture.
               Lifecycle: Offered → Accepted/Declined → Fulfilled/No-show.

Key domain events (domain-model.md §6):
  OfficialAssignmentOffered, AssignmentAccepted,
  AssignmentDeclined, AssignmentFulfilled.

Invariants (domain-model.md §9.27–28):
  - An Official cannot hold accepted Assignments for two overlapping Fixtures.
  - Fulfilment requires prior acceptance (no skipping lifecycle).

This package will contain:
  entities.py      — Assignment entity.
  value_objects.py — OfficialQualification, AssignmentStatus,
                     OfficialAvailability.
  events.py        — Domain events for the officiating context.
  exceptions.py    — OfficialDoubleBooked, InvalidAssignmentTransition.
  repository.py    — AssignmentRepository port.
  services.py      — OfficialMatchingService (availability + qualifications).
"""
