"""
Activity application layer.

Commands:
  DraftEvent, PublishEvent, OpenRegistration, CloseRegistration,
  CancelEvent, CompleteEvent, SettleEvent,
  RegisterForEvent, WithdrawRegistration, CheckInParticipant,
  MarkNoShow.

Queries:
  GetEvent, ListEvents, GetEventRoster, GetWaitlist,
  GetRegistrationStatus.

Sagas:
  RegistrationPaymentSaga — Registration + Payment coordination
                            (event-storming.md §5.1). The canonical
                            eventual-consistency seam.

Ports defined here:
  None specific to activity (uses shared PaymentPort and NotificationPort).
"""
