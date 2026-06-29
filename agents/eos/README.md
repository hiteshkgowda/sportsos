# EOS — Sports Intelligence Agent

**Owner:** AI
**Status:** Placeholder — populated in the EOS milestone (Growth phase).

## Purpose

The EOS agent implements the Sports Intelligence layer of SportsOS. It is the automated expression of the AI co-pilot vision from the PRD (§11) and architecture (§7).

## What it does (by autonomy rung)

### Answer (Milestone: Growth)
- Answers Organizer/Club/Player questions grounded in their real data.
- "How full is my event?" → reads Event read model.
- "Which members haven't paid?" → reads Payment outstanding view.
- Summarizes channels; identifies unanswered questions.

### Draft (Milestone: Scale)
- Drafts a payment reminder message for organizer approval.
- Generates a conflict-free fixture schedule for organizer review.
- Proposes re-engagement outreach for at-risk members.

### Supervised Action (Milestone: EOS)
- Auto-promotes waitlist on withdrawal (within policy).
- Auto-sends dues reminders on a schedule.
- Auto-reschedules fixtures around cancelled venue slots.

## Guardrails (non-negotiable)

- Every action is issued as a command to the backend API — the aggregate validates it.
- Every action is logged as `AIActionDrafted/Approved/Executed` event.
- No action executes without the appropriate autonomy rung being enabled for the scope.
- EOS cannot see data outside the requesting actor's RBAC scope.
