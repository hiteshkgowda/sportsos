"""
Discovery application layer.

Commands:
  IndexCommunity, IndexEvent, IndexVenue, IndexUser,
  RemoveFromIndex, UpdateIndex.

Queries:
  Search (communities/events/venues/users/tournaments),
  GetRecommendations, GetNearbyEvents, GetPersonalizedFeed.

Ports defined here:
  SearchIndexPort          — full-text/faceted search backend.
  SemanticSearchPort       — vector/embedding-based semantic search.
  RecommendationEnginePort — personalization backend.
"""
