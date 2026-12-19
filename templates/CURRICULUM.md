# Curriculum: {{COURSE_NAME}}

The static study plan for this course. **No progress is recorded here**:
statuses, quiz history, and the session log live in `state/`.

The primary source (`{{PRIMARY_SLUG}}`) leads: units are studied in its
order. Clarifying sources ({{CLARIFYING_SLUGS}}) support with detail, limits,
and comparisons. {{EXAM_LINE}}

## Phase A — units

| # | Unit | {{PRIMARY_SLUG}} pp. | KB area(s) |
|---|------|----------------------|------------|
| 1 | {{Unit name}} | {{N–M}} | {{area-slug}} |

{{Notes: primary-source pages that are not a unit (e.g. an exam-prep chapter feeding Phase B), cross-source areas, and anything a unit deliberately skips.}}

## Phase B — exam-led preparation

<!-- Only when course.json has "exam"; otherwise replace this section with:
"No exam is configured: the course is complete when all units are [q]." -->

Entered when all units are `[q]`. One walkthrough per exam domain.

- exam-overview — format, domains and weights, scoring, time strategy (`kb/exam/overview.md`)
- domain-1-walkthrough — {{D1 name}} ({{weight}}%) (`kb/exam/domain-1.md`)
- comparisons-drill — "X vs Y" decision drills (`kb/exam/comparisons.md`)
- timed-question-sets — mixed, exam pace, domain-weighted; readiness call

## Session state

All learning state is in `state/`. If `state/progress.md` is missing,
recreate `state/` from this file using the engine's `templates/`:

- `state/progress.md`: one `- [ ] <#> <Unit>` line per Phase A unit above;
  the Phase B checklist (if this course has an exam); a Session log. Restore
  statuses from history rather than resetting them: a unit is `[q]` if
  `state/quiz-log.md` has a `PASS` line for its `unit-NN` scope, `[s]` if it
  was studied or quizzed, else `[ ]`. Log the recreation.
- `state/quiz-log.md` (only if missing): header only.
- `state/quiz-bank/` (only if missing): empty directory.
