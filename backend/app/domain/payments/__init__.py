"""
Payments bounded context — domain layer.

Owns: Payment, Dues, Payout/Settlement. The domain MEANING of money
movement tied to causes. Does NOT own card processing — that is an
external system wrapped behind an anti-corruption layer in
infrastructure/external/payments/.

Key aggregates (domain-model.md §3.12):
  Payment — owns amount (Money), payer, payee, cause reference,
            status, and payout linkage.

Key domain events (domain-model.md §6):
  PaymentInitiated, PaymentAuthorized, PaymentSucceeded, PaymentFailed,
  PaymentRefunded, DuesCharged, DuesPaid, DuesOverdue,
  PayoutInitiated, PayoutSettled.

Invariants (domain-model.md §9.29–34):
  - Every Payment has exactly one domain cause.
  - Payment amount is immutable once succeeded; changes = Refund event.
  - A participant is never charged twice for the same cause (idempotency).
  - Money is never mixed across Currencies in a single Payment.
  - Payout never exceeds the net collected, entitled amount.
  - EventCancelled/BookingCancelled trigger refunds per policy;
    Settlement is blocked while refund obligations remain.

This package will contain:
  entities.py      — Payment, Dues, Payout entities.
  value_objects.py — Money, Currency, PaymentStatus, PaymentCause,
                     PayoutStatus.
  events.py        — Domain events for the payments context.
  exceptions.py    — DuplicatePayment, InsufficientFunds, etc.
  repository.py    — PaymentRepository port.
  services.py      — IdempotencyService, RefundCalculationService.
"""
