"""
Competition bounded context — domain layer.

The differentiating core of SportsOS. Owns: Tournament, Format, Fixture,
Bracket, Standing, Result, tournament-entry Registration.

Key aggregates (domain-model.md §3.7–3.8):
  Tournament — aggregate root. Owns Fixtures, Format, entrant list,
               Standings, and the Bracket. The hardest, most defensible
               domain logic.
  Fixture    — entity within Tournament. A single scheduled contest
               between two sides. Owns its Result.

Key domain events (domain-model.md §6):
  TournamentCreated, TournamentEntryOpened, TeamEnteredTournament,
  TournamentEntryClosed, BracketGenerated, FixturesScheduled,
  FixtureScheduled, FixtureRescheduled, FixtureStarted,
  ResultRecorded, FixtureCompleted, StandingsUpdated,
  RoundCompleted, TournamentCompleted, TournamentCancelled.

Invariants (domain-model.md §9.17–23):
  - Tournament cannot start without a valid Bracket/schedule.
  - Entry list frozen after TournamentEntryClosed.
  - A side cannot be scheduled in overlapping Fixtures.
  - Fixture cannot be Completed without a recorded Result.
  - Standings are derived from Results only — never authored directly.
  - Tournament Completed only when all required Fixtures are Completed.
  - Rescheduling must not create Venue/Official conflicts.

This package will contain:
  entities.py      — Tournament, Fixture, Standing, Result entities.
  value_objects.py — Format (knockout/round-robin/etc.), Score,
                     TournamentStatus, FixtureStatus, BracketStructure.
  events.py        — Domain events for the competition context.
  exceptions.py    — InvalidBracket, NoBracketGenerated, etc.
  repository.py    — TournamentRepository port.
  services.py      — BracketGenerationService, SchedulingService,
                     StandingsDerivationService.
"""
