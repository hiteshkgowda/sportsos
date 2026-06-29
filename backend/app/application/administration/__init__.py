"""
Administration application layer.

Commands:
  RaiseDispute, ResolveDispute, ReportContent, ReviewReport,
  TakeModerationAction, GrantPlatformRole, SuspendUser,
  UpdatePolicy, IssueOperatorRefund.

Queries:
  GetDisputeQueue, GetDisputeDetail, GetModerationQueue,
  GetAuditTrail, GetPlatformHealthDashboard, GetComplianceReport.

Note: All administration commands are subject to Platform Admin
role in Platform scope. Separation of duties is enforced.
Every sensitive command produces an AuditRecord as a side effect.
"""
