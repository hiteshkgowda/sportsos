"""
Administration bounded context — domain layer.

Owns: Dispute, moderation case, audit record, policy. Platform-level
trust & safety and operator tooling.

Key aggregates:
  Dispute         — a raised conflict requiring operator resolution.
  ModerationCase  — a reported content/user requiring review.
  AuditRecord     — immutable record of sensitive actions.
  Policy          — a platform or regional policy document.

Key domain events (domain-model.md §6):
  DisputeRaised, DisputeResolved, ContentReported,
  ReportReviewed, ModerationActionTaken, PolicyUpdated,
  AuditEntryRecorded.

Invariants:
  - All sensitive actions (money, access changes, AI actions, trust &
    safety actions) produce an immutable AuditRecord.
  - Separation of duties: a Platform Admin cannot act as a participant
    for personal benefit within the same scope.
  - Dispute resolution with a refund triggers the Refund saga.

This package will contain:
  entities.py      — Dispute, ModerationCase, AuditRecord, Policy.
  value_objects.py — DisputeStatus, ModerationDecision, SeverityLevel,
                     AuditContext.
  events.py        — Domain events for the administration context.
  exceptions.py    — DisputeNotFound, PolicyViolation.
  repository.py    — DisputeRepository, AuditRepository ports.
  services.py      — DisputeResolutionService, AuditService.
"""
