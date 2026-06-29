"""
Communication application layer.

Commands:
  CreateChannel, PostMessage, PostAnnouncement,
  SendDirectMessage, RemoveMessage, ArchiveChannel.

Queries:
  GetChannel, ListChannelMessages, GetDirectMessages,
  GetUnreadCount.

Ports defined here:
  RealtimeDeliveryPort — delivers messages to connected clients in
                         real time (WebSocket adapter in infrastructure/).
"""
