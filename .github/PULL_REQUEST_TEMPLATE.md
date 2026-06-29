# Pull Request

## Milestone / ticket

<!-- Link to the milestone or issue this PR implements. e.g. Milestone 1.1.1 / Closes #42 -->

## Summary

<!-- What does this PR do? One paragraph. -->

## Changes

<!-- Bullet list of the meaningful changes. Not a file list — a change list. -->

- 

## Domain alignment checklist

These are mandatory for any PR that touches business logic, events, or authorization.

- [ ] All new code uses Ubiquitous Language from `docs/domain-model.md §2`
- [ ] No domain invariant from `docs/domain-model.md §9` is violated
- [ ] New domain events are past-tense, carry the standard envelope, and are listed in `docs/domain-model.md §6`
- [ ] RBAC is enforced: the operation checks (Capability × Scope × Role) — `docs/capability-map.md §7`
- [ ] Cross-context interaction is async (events) unless a sync read-time need is documented
- [ ] If a saga is introduced, compensation paths are implemented and tested
- [ ] If EOS/AI acts, it does so through the owning aggregate's contract under RBAC — no bypass

## Engineering checklist

- [ ] Type hints on all new functions
- [ ] No magic numbers — named constants or config
- [ ] Structured logging with correlation ID, actor, and scope context
- [ ] Input validated at boundaries (Pydantic v2 schemas)
- [ ] Unit tests for all new logic (no feature is complete without tests)
- [ ] Integration tests where a real dependency is touched
- [ ] Edge cases and failure scenarios covered in tests
- [ ] N+1 queries avoided (verify with `DATABASE_ECHO=true` in dev)
- [ ] `ruff`, `mypy`, `pytest` all pass locally

## ADR required?

<!-- Does this PR introduce an architectural decision that affects module boundaries, the event backbone, or RBAC? If so, a new ADR in docs/adr/ is required. -->

- [ ] No new ADR needed
- [ ] ADR included in this PR: `docs/adr/XXXX-title.md`
- [ ] ADR needed but filed separately: link

## Screenshots / recordings

<!-- For frontend changes: screenshot or recording of the golden path and at least one edge case. -->

## Deployment notes

<!-- Anything special about deploying this? Migrations, config changes, feature flags to enable, rollback steps. -->
