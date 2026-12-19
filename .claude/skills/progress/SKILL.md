---
name: progress
description: Use when the user asks where they are in the selected course, what to do next, how their quizzes are going, or opens a session without saying what they want.
---

# Progress

Read-only orientation: write nothing. If `state/progress.md` is missing, say
so, report what `state/quiz-log.md` shows, and note that the next `/study`,
`/quiz`, or `/exam-prep` recreates it.

Paths are relative to the selected course workspace `.courses/<slug>/`. If
no course is selected, list the slugs under `.courses/` and ask for
`/use <slug>` (or `/add-course <slug>` if there are none), and stop.

## 1. Read

`course.json`, `CURRICULUM.md`, `state/progress.md`, `state/quiz-log.md`, and
the status line, any `Build in progress` line, and area statuses in
`kb/INDEX.md`. If `course.json` or `CURRICULUM.md` is missing, the course is
not (fully) initialized: recommend `/init-course` and stop.

## 2. Report, briefly

- **Phase:** A (units), B (exam prep), or complete.
- **Units:** count `[q]` and `[s]`, and the position ("unit 5 of 15:
  <name>").
- **Quizzes:** the last 3–5 results and the trend; with an exam in Phase B,
  per-domain latest scores against the pass mark.
- **KB:** BUILT (date, or raw-only), building (started date), or NOT YET
  BUILT; when not built, which areas are usable (`distilled`).

## 3. Recommend one next action

One action with a one-line why, by this priority:

1. KB not built, no build in progress, and the next unit's area not usable
   → `/init-course` (it resumes). With a build in progress, say the unit can
   start once its area is `distilled`.
2. First unit not yet `[q]`: if it is `[s]`, `/quiz <unit>`; otherwise
   `/study <unit>`.
3. All units `[q]` and the course has an exam → the next unchecked Phase B
   item via `/exam-prep`.
4. All units `[q]`, no exam (or every Phase B item checked) → say the course
   is complete; there is no required next step.
