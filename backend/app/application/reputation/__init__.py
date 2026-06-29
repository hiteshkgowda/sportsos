"""
Reputation application layer.

Commands:
  RecordReputationSignal, RebuildReputation.

Queries:
  GetReputationProfile, GetSkillRating, GetReputationHistory.

Note: Reputation is driven by events from other contexts
(check-in, no-show, assignment fulfilment, results). It never accepts
arbitrary write commands from users — signals derive from recorded facts.
"""
