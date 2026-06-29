"""
AI / LLM provider adapter — implements LLMProviderPort.

Supports multiple providers (Anthropic, OpenAI, Gemini) behind a
single port interface. Provider selection is controlled by LLM_PROVIDER
env var; additional providers can be added without changing callers.

Never imported by domain/ or application/. EOS reasoning happens through
the port defined in application/eos/.
"""
