"""
Notifications application layer.

Commands:
  RequestNotification, UpdateNotificationPreferences.

Queries:
  GetNotificationInbox, GetUnreadNotificationCount,
  GetNotificationPreferences.

Ports defined here:
  EmailDeliveryPort — sends email via external provider.
  SmsDeliveryPort   — sends SMS via external provider.
  PushDeliveryPort  — sends push notifications via FCM/APNS.

Note: Notifications is driven entirely by Domain Events from other
contexts (it has no commands users directly invoke for delivery).
The NotificationRequested command is issued by event-handling policies.
"""
