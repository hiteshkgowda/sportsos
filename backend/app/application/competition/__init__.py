"""
Competition application layer.

Commands:
  CreateTournament, OpenTournamentEntry, CloseTournamentEntry,
  EnterTournament, GenerateBracket, ScheduleFixtures,
  StartTournament, RescheduleFixture, StartFixture,
  RecordResult, CompleteTournament, CancelTournament.

Queries:
  GetTournament, ListTournaments, GetBracket, GetStandings,
  GetFixture, GetFixtureSchedule, ListEntrants.

Sagas:
  TournamentCreationSaga  — coordinates entry close → bracket → scheduling
                            → venue bookings + official assignments
                            (event-storming.md §5.2).
  FixtureRescheduleSaga   — revalidates Bookings + Assignments on reschedule.
"""
