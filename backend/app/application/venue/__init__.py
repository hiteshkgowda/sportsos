"""
Venue application layer.

Commands:
  ListVenue, UpdateVenueDetails, UnlistVenue,
  PublishAvailability, UpdateAvailability,
  RequestBooking, ConfirmBooking, CancelBooking, CompleteBooking.

Queries:
  GetVenue, ListVenues, GetVenueAvailability, GetBooking,
  ListBookings, CheckSlotAvailability (sync — read-time conflict check).

Sagas:
  VenueBookingPaymentSaga — Booking + Payment coordination with
                            slot-hold + confirm-on-payment pattern
                            (event-storming.md §5.3).
"""
