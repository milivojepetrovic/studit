---
name: study
description: Use when the user is working through a unit of the selected course (watching, reading), asks questions about the material, or says they finished a unit and want the wrap-up.
---

# Study: Unit Companion and Wrap-up

The user consumes the unit from the primary source themselves. This skill is
the companion at their side, in two modes. **Do not lecture the unit**: the
source does that.

Paths are relative to the selected course workspace `.courses/<slug>/`. If
no course is selected, ask for `/use <slug>` or `/add-course <slug>` and stop.

## Setup

1. Read `course.json`, `CURRICULUM.md`, and `state/progress.md`. If
   `state/progress.md` is missing, recreate it first (rules in CLAUDE.md →
   "Recreating `state/progress.md`").
2. The unit is the argument if given (number or name), else the first unit
   that is not `[q]`. Take its primary page range and KB area(s) from the
   CURRICULUM table.
3. Check the area's status in `kb/INDEX.md`. `distilled` or `built`: use its
   files. `raw-only` or `pending`: say so, and work from the unit's raw page
   ranges (CURRICULUM table, `BUILD-PLAN.md`) by grep.
4. Say in one line which unit you are companion for (e.g. "Unit 5 of 15:
   <name>, <primary> pp. N–M").

## Mode 1: Companion (while the user works through the unit)

For each question:

- Answer from the unit's `kb/areas/<area>/` files first; use clarifying-source
  material for limits, gotchas, and comparisons; grep
  `raw/<source-slug>/pages-*.txt` as the fallback. Cite source pages
  `(<slug> p. N)`, never KB paths.
- Point proactively to useful source pages: "the guide's sheet on this,
  pp. N–M, has limits the course skips"; "this trade-off comes back in
  unit 9".
- Keep answers tight; go deeper on request. Pitch to `course.json` →
  `audience`.
- Sources win over model memory: supplement freely, never contradict, and
  say so on conflict. If a topic is a known source omission
  (`BUILD-REPORT.md`) or absent from the sources, say so instead of filling
  it from memory.

## Mode 2: Wrap-up (the user says they finished the unit)

1. **Recap.** A distilled checklist, not a re-teach: the decision boundaries,
   limits, and gotchas that matter (with an exam: what the exam tests, from
   the area's `## Exam angle`), with the source pages worth re-reading.
2. **Quick check.** 3–5 conversational questions on the unit's core
   decisions, **one at a time**: wait for each answer, then correct or
   confirm it with a citation before asking the next.
3. **Bookkeeping.** In `state/progress.md`, mark the unit `[s]` unless it is
   already `[q]` (never downgrade a `[q]`). Append a Session log line
   (`- YYYY-MM-DD — studied unit N <name>; quick check X/Y`). Recommend
   `/quiz` for this unit (a unit is complete only at `[q]`), or, if it was
   already `[q]`, the next action per the priority in CLAUDE.md.
