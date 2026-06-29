"""
EOS (Sports Intelligence) bounded context — domain layer.

Owns: AI insight models, recommendation outputs, action-log records.
EOS is a CONSTRAINED OBSERVER-PRINCIPAL (architecture.md §7):
  - It observes the event backbone and entitled read models.
  - It owns ONLY its derived state (insights, recommendations, action log).
  - It owns NO business aggregate and NO core invariant.
  - It acts ONLY by issuing commands through the owning aggregates,
    which validate them as they would any human command.
  - It CANNOT bypass any domain invariant or RBAC rule.
  - Removing EOS leaves every flow operational by human action.

Autonomy ladder (capability-map.md §6):
  Answer          — read-only Q&A and insight; no state change.
  Draft           — produces proposed command (AIActionDrafted);
                    a human approves before execution.
  Supervised      — EOS executes, with full audit and override,
                    for trusted capabilities/scopes. (EOS band only.)

Key domain events (domain-model.md §6):
  RecommendationGenerated, OperationalInsightRaised,
  AIActionDrafted, AIActionApproved, AIActionExecuted.

This package will contain:
  entities.py      — Insight, Recommendation, AIActionRecord entities.
  value_objects.py — InsightType, AutonomyRung (answer/draft/supervised),
                     ConfidenceScore, ObservationWindow.
  events.py        — EOS-emitted domain events.
  repository.py    — InsightRepository, ActionLogRepository ports.
  services.py      — ObservationService, RecommendationService,
                     AutonomyGuardService (enforces RBAC + rung policy).
"""
