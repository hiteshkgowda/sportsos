"""
Communication bounded context — domain layer.

Owns: Channel, Message, Announcement.
Contextual conversation space bound to an operational object.

Key aggregates (domain-model.md §3.15):
  Channel — aggregate root. Belongs to exactly one parent object
            (Community/Event/Team/Tournament). Enforces participation
            rules consistent with parent's membership.

Key domain events (domain-model.md §6):
  ChannelCreated, MessagePosted, AnnouncementPosted,
  MessageRemoved, ChannelArchived.

Invariants (domain-model.md §9.35):
  - A User may only post in a Channel whose parent they belong to
    (or hold a Role permitting it).
  - Channels are created/archived with their parent objects.

This package will contain:
  entities.py      — Channel, Message, Announcement entities.
  value_objects.py — ChannelType, MessageStatus, ParticipantRef.
  events.py        — Domain events for the communication context.
  exceptions.py    — NotAChannelParticipant, ChannelNotFound.
  repository.py    — ChannelRepository port.
  services.py      — ModerationService (scope-level).
"""
