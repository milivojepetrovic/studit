---
name: exam-prep
description: Use when the selected course has an exam and the user wants final exam preparation - exam overview, domain walkthroughs, comparison drills, timed practice sets, or a readiness assessment - typically after all units are quizzed.
---

# Exam Prep (Phase B)

Exam-led final preparation, by exam domain.

Paths are relative to the selected course workspace `.courses/<slug>/`. If
no course is selected, ask for `/use <slug>` or `/add-course <slug>` and stop.
If `state/progress.md` is missing, recreate it first (rules in CLAUDE.md →
"Recreating `state/progress.md`").

## Gate

- If `course.json` has no `exam`, say that this course has no Phase B and
  stop (with all units `[q]`, the course is complete).
- If any unit is not `[q]` in `state/progress.md`, list those units and let
  the user decide whether to proceed anyway.

## 1. Orient

Read `course.json` → `exam` (domains, weights, pass mark, duration and
question count if present), the Phase B items in `CURRICULUM.md`, their
checkboxes in `state/progress.md`, and `state/quiz-log.md`. Work on the item
the user asks for, else the first unchecked one, in the order listed.

Domain n is the n-th entry of `exam.domains`. It is named `domain-n`
everywhere: its KB file `kb/exam/domain-n.md`, its Phase B item
`domain-n-walkthrough`, its quiz scope, bank `**Domain:**` tags, and log
breakdowns. Show the user the domain's id and name alongside.

## 2. Items

- **exam-overview:** from `kb/exam/overview.md`: format, domains and weights,
  scoring, time strategy, the source's exam tips. Short segments with checks,
  not a monologue. Check the item when done.
- **domain-n-walkthrough:** from `kb/exam/domain-n.md` and the areas it points
  to: the domain's task statements and key scenarios; link each back to its
  unit; flag weak spots from quiz history (missed concepts in
  `state/quiz-log.md`). Finish with a 10-question domain quiz: run `/quiz`
  sections 2–4 with scope `domain-n` and count 10 (a fresh bank, one
  question at a time, logged with PASS/FAIL). Check the item after the domain
  quiz, whatever its score; the readiness call tracks the score.
- **comparisons-drill:** from `kb/exam/comparisons.md`: rapid drills, one at a
  time: a one-line scenario, the user picks the option and says why; correct
  from the table with citations. Log each drill session as
  `- YYYY-MM-DD — comparisons-drill — X/Y — bank file: none (drill) — tables: <drilled tables>; missed: <pairs>`.
  To resume, read earlier drill lines and start with the tables not yet
  drilled. Check the item when every table in `kb/exam/comparisons.md` has
  been drilled.
- **timed-question-sets:** default 15 mixed questions. Bank: a fresh
  `mixed-*` bank, else launch `quiz-generator` with the workspace path, scope
  `mixed`, the count, the domain list as `domain-<n>` with id, name, and
  weight, every `kb/exam/domain-*.md` plus the area files they point to, the
  question style, and all past `mixed-*` banks to avoid. Fill its `Generated:`
  date and set `Used: YYYY-MM-DD (started)` before the first question.
  Exam conditions: present each question, record
  the answer, give **no feedback until the end**. Pace = `duration_min` /
  `question_count` per question if configured, else ~2 minutes; tell the user
  the time budget for the set at the start. At the end: score, per-domain
  breakdown, then review every miss together (why correct, why each
  distractor is wrong, citations). Log with PASS/FAIL (overall score vs.
  pass mark) and the breakdown in the notes (`domain-1 4/5, domain-2 3/4, …`),
  and set the bank's `Used:` line to the date.

## 3. Readiness call

After each domain quiz or timed set: per domain, the score trend from
`state/quiz-log.md` (domain quizzes plus the timed-set breakdowns) against
`exam.pass_mark_pct`. Be direct: ready or not, and what to fix first (the
weakest domain by weight × gap, with the units and pages to revisit). Check
`timed-question-sets` once the latest set and every domain's latest score
are at or above the pass mark.

## 4. Close out

Update the checkboxes in `state/progress.md`, append a Session log line, and
recommend the next unchecked item, or, with everything checked and the
readiness call positive, say the user is ready to sit the exam.
