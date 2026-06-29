# benchmark/

**Owner:** Engineering / Backend
**Purpose:** Performance benchmarks for critical paths.

## Planned structure

```
benchmark/
├── api/              # HTTP endpoint benchmarks (Locust or k6).
│   ├── event_registration.py  # The canonical hot path.
│   ├── tournament_schedule.py # Compute-heavy scheduling.
│   └── discovery_search.py   # Read-heavy discovery queries.
│
├── domain/           # Pure domain logic micro-benchmarks (pytest-benchmark).
│   ├── bracket_generation.py
│   └── standings_derivation.py
│
└── results/          # Benchmark run results (gitignored — generated).
```

## Targets (to be established per milestone)

| Path | P50 | P99 |
|------|-----|-----|
| Event registration (paid) | < 200ms | < 500ms |
| Tournament bracket generation | < 500ms | < 2s |
| Discovery search | < 100ms | < 300ms |

## Rules

- Benchmarks are not run in CI by default (they depend on load).
- Run manually against a staging environment that mirrors production capacity.
- Results are compared against established baselines to detect regressions.
- N+1 query violations surface as benchmark regressions — the benchmark is the test.
