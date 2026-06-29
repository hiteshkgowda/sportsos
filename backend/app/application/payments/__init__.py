"""
Payments application layer.

Commands:
  InitiatePayment, AuthorizePayment, CapturePayment,
  RequestRefund, ApproveRefund, IssueRefund,
  ChargeDues, InitiatePayout.

Queries:
  GetPayment, GetPaymentStatus, ListOutstandingPayments,
  GetRefundStatus, GetPayoutSummary, GetReceipt.

Sagas:
  RefundProcessingSaga — cancellation → refund compute → issue refund
                         → unblock settlement (event-storming.md §5.4).
  SettlementSaga       — post-operation settlement with refund-obligation
                         gating (event-storming.md §5.6).

Ports defined here:
  PaymentProcessorPort — interface wrapping external payment provider.
                         ONLY adapter that touches real money movement.
  PayoutPort           — interface for settling to external accounts.
"""
