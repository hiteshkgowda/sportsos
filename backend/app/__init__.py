"""
SportsOS backend application package.

Architectural layers (inside → outside):
  domain/         — Entities, value objects, domain events, domain services.
                    No dependencies on any outer layer.
  application/    — Use cases (commands + queries), application services,
                    ports (interfaces the application needs from the outside).
  infrastructure/ — Adapters: persistence, event backbone, external systems,
                    cache. Implements ports defined in application/.
  interfaces/     — Transport adapters: HTTP (FastAPI), WebSocket.
                    Depends on application/ only.
  shared/         — Shared kernel: base domain classes, event envelope,
                    cross-cutting types. Imported by all layers.

Each layer is subdivided by bounded context (domain-model.md §7):
  identity, community, activity, competition, venue, officiating,
  payments, communication, notifications, discovery, reputation,
  analytics, eos, administration.

See docs/architecture.md for the full platform design.
"""
