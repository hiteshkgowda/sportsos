# Agents

**Owner:** AI / Architecture
**Purpose:** AI agent implementations for the EOS (Sports Intelligence) layer.

## Architecture position

Agents live outside the main backend application but are a client of its event stream and API contracts. They implement the **EOS/AI layer** described in architecture.md §7 and domain-model.md §7:

- They **observe** the event backbone (downstream consumer).
- They **act** only by calling the backend's public API (issuing commands through the owning aggregates).
- They hold **no business invariant** and **cannot bypass RBAC** or domain rules.
- They are **modular and removable** — removing them leaves the backend fully operational.

## Structure (populated in EOS milestone)

```
agents/
├── eos/                  # Sports Intelligence agent(s)
│   ├── core/             # Core EOS agent logic (LangGraph graphs)
│   │   ├── observer.py   # Event stream consumer — builds context
│   │   ├── assistant.py  # Answer rung — Q&A grounded in real context
│   │   ├── planner.py    # Draft rung — proposes actions for human approval
│   │   └── executor.py   # Supervised rung — executes approved actions
│   ├── tools/            # LangGraph tool definitions (backend API calls)
│   ├── prompts/          # System prompts and templates
│   ├── memory/           # Retrieval / vector memory (Qdrant)
│   └── README.md
│
├── shared/               # Shared agent utilities
│   ├── client/           # Typed API client for the backend
│   ├── events/           # Event stream subscriber
│   └── auth/             # Agent auth (machine principal credentials)
│
└── README.md             # This file
```

## Technology

- **LangGraph** — agent graph orchestration.
- **Anthropic / OpenAI / Gemini** — LLM reasoning (provider-swappable).
- **Qdrant** — vector memory for semantic retrieval.
- **Whisper / Pyannote** — audio transcription (future milestone).

## Autonomy ladder

All agents operate on the three-rung ladder from capability-map.md §6:
1. **Answer** — read-only; no state change. Available from Growth phase.
2. **Draft** — proposes a command; human approves before execution.
3. **Supervised** — executes within policy; audited, overridable. EOS band only.

No agent may advance beyond the rung permitted by its scope's `FEATURE_EOS_AUTONOMY_LEVEL` configuration.
