"""
Venue bounded context — domain layer.

Owns: Venue aggregate, Availability (Time Slots), Booking.

Key aggregates (domain-model.md §3.10–3.11):
  Venue   — aggregate root. Owns Time Slots and Bookings.
            The authority on "is this slot free and who has it."
  Booking — entity within Venue aggregate. A reservation of a Time Slot.

Distinguished from Registration:
  Booking      — about reserving physical space/time.
  Registration — about a person/team committing to participate.

Key domain events (domain-model.md §6):
  VenueListed, AvailabilityPublished, VenueUnlisted,
  BookingRequested, VenueBooked (BookingConfirmed),
  BookingCancelled, BookingCompleted.

Invariants (domain-model.md §9.24–26):
  - No two confirmed Bookings may overlap the same Venue Time Slot.
  - Booking only against published, available Time Slots.
  - Cancellation frees the slot and applies the Venue's CancellationPolicy.

This package will contain:
  entities.py      — Venue, Booking entities.
  value_objects.py — TimeSlot, Address, Location, BookingStatus,
                     CancellationPolicy, VenueType.
  events.py        — Domain events for the venue context.
  exceptions.py    — TimeSlotConflict, SlotNotAvailable, etc.
  repository.py    — VenueRepository port.
  services.py      — AvailabilityService, ConflictDetectionService.
"""
