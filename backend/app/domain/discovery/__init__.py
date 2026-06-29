"""
Discovery bounded context — domain layer.

Owns: Search and recommendation domain models.
A downstream consumer of the event backbone: it indexes emitted facts
and makes the platform's public surface findable, personalized, and
relevance-ranked. Nothing core depends on it.

Key domain events (domain-model.md §6):
  RecommendationGenerated, SearchPerformed (analytics signal).

Domain rules:
  - Search/discovery results never expose objects beyond their declared
    Visibility (domain-model.md §9.37).
  - Privacy boundaries are respected: results are scoped to what the
    requesting actor is entitled to see.

This package will contain:
  entities.py      — SearchIndex entry, Recommendation entities.
  value_objects.py — SearchQuery, SearchFilter, Visibility,
                     RecommendationReason, RelevanceScore.
  events.py        — Domain events for the discovery context.
  exceptions.py    — SearchUnavailable, etc.
  repository.py    — SearchRepository, RecommendationRepository ports.
  services.py      — RelevanceService, PersonalizationService.
"""
