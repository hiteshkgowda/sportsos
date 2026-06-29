"""
Payment processor adapter — anti-corruption layer.

Wraps the configured payment provider (default: Stripe) behind the
PaymentProcessorPort defined in application/payments/.

This is the ONLY place in the entire codebase that imports Stripe
(or any payment provider SDK). If the provider changes, only this
adapter changes.

Responsibilities:
  - Translate domain PaymentInitiated command into provider API calls.
  - Translate provider webhooks (payment_intent.succeeded, etc.) into
    domain PaymentSucceeded / PaymentFailed / PaymentRefunded events.
  - Enforce idempotency on payment initiation (per cause identity).
  - Never expose the provider's model to application/ or domain/.

Provider selection: controlled by PAYMENT_PROVIDER env var.
"""
