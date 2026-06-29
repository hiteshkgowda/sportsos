"""
EOS application layer.

Commands:
  GenerateInsight, GenerateRecommendation,
  DraftAction, ApproveAction, ExecuteAction (supervised).
  AskAssistant (Answer rung — read-only Q&A).

Queries:
  GetInsights, GetRecommendations, GetActionLog,
  GetAutonomyPolicy (what rungs are enabled for a scope).

Ports defined here:
  LLMProviderPort       — interface for OpenAI / Anthropic / Gemini.
  VectorStorePort       — interface for Qdrant (semantic retrieval).
  EOSObservationPort    — read access to cross-context read models
                          (scoped to the requesting actor's entitlements).

Autonomy guard (critical):
  Every action proposed by EOS is validated by the owning aggregate
  via the standard command contract. EOS holds no shortcut.
  The AutonomyGuardService (domain/eos/) enforces RBAC + rung policy
  before any action is executed.
"""
