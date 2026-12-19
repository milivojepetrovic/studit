---
name: quiz
description: Use when the user wants to be quizzed or tested on a unit or exam domain of the selected course, wants to verify a studied unit, or wants to retake a failed quiz.
---

# Quiz

Verify a unit (or exam domain) with questions from a bank written by the
`quiz-generator` sub-agent. Passing a unit quiz is what marks the unit
complete (`[q]`).

Paths are relative to the selected course workspace `.courses/<slug>/`. If
no course is selected, ask for `/use <slug>` or `/add-course <slug>` and stop.
If `state/progress.md` is missing, recreate it first (rules in CLAUDE.md →
"Recreating `state/progress.md`").

## 1. Scope and size

- Scope from the argument: a unit (number or name) → `unit-NN` (two digits,
  e.g. `unit-03`); an exam domain (id, number, or name) → `domain-N` (its
  position in `course.json` → `exam.domains`). Domains exist only when the
  course has an exam.
- No argument: the most recently studied `[s]` unit (latest in the Session
  log). If no unit is `[s]`, ask which unit to quiz.
- Default 8 questions; the user may ask for another count.
- Pass mark: `course.json` → `exam.pass_mark_pct`, else 75%.

## 2. Get a bank

A bank is **fresh** when its `Used:` line is `no`. Any bank whose questions
the user has seen (fully or partly) is used. Retakes always get a fresh bank,
so no question the user has seen comes back.

1. Glob `state/quiz-bank/<scope>-*.md` and read their `Used:` lines.
2. Use a fresh bank with at least the requested count.
3. Otherwise, launch `quiz-generator` (`subagent_type: quiz-generator`) with:
   - the workspace path `.courses/<slug>/`;
   - scope slug and count;
   - the files to ground in: for a unit, its `kb/areas/<area>/` files (from
     the CURRICULUM table) and primary/clarifying raw page ranges (from
     `BUILD-PLAN.md`); for `raw-only` areas, the raw ranges only; for
     `domain-N`, `kb/exam/domain-N.md` and the area files it points to;
   - the question style (`exam.question_style`, or "no exam");
   - for `domain-N`: the domain list as `domain-<n>` with id, name, and
     weight, and which one is in scope;
   - every existing bank for this scope, as files to avoid repeating.
4. Replace `Generated: DATE` in the bank with today's date.
5. Before showing the first question, set the bank's `Used:` line to
   `YYYY-MM-DD (started)`, so an interrupted quiz never reuses it.

Read the bank yourself; never show the user the answer lines.

## 3. Run it, one question at a time

- Present the scenario and options (with "(Select TWO/THREE)" where marked).
  Then wait.
- **Never reveal or hint at the answer before the user commits** to one.
- After each answer: correct or incorrect; why the correct option is right;
  why each other option is wrong; source citations `(<slug> p. N)`.
- Track misses and the concept each tested (the `**Tests:**` line).

## 4. Score and log

1. Report the score and a one-line read (what is solid, what is shaky).
2. Decide PASS or FAIL (section 5 for units; for a domain, score ≥ pass
   mark).
3. Append to `state/quiz-log.md`:
   `- YYYY-MM-DD — <scope> — <score>/<total> — bank file: state/quiz-bank/<file> — <PASS|FAIL>; missed: <concepts>`
4. Set the bank's `Used:` line to `YYYY-MM-DD`.

If the user stops partway, log the partial score with `INCOMPLETE` instead of
PASS/FAIL; the bank stays used and no status changes.

## 5. Update progress (unit scope)

- **Pass** (score ≥ pass mark and no miss on a fundamental concept of the
  unit): mark the unit `[q]` in `state/progress.md`. A concept is
  fundamental if it is listed in the unit area's `## Exam angle` (or
  `## Key points`) section (a `raw-only` area has none, so the score alone
  decides). If a miss was on one, the quiz fails whatever the
  score; say which concept.
- **Fail:** leave the unit as it is: `[s]` stays `[s]`, and a unit already
  `[q]` keeps `[q]` (a failed retake never downgrades it). Point to the
  missed concepts and their source pages; suggest `/study <unit>` and a
  retake, which will use a fresh bank.
- A domain-scope quiz changes no unit status; its log line feeds the
  readiness call in `/exam-prep`.
- Append a Session log line, then recommend the next action per the priority
  in CLAUDE.md (after the last unit's `[q]`: Phase B if there is an exam,
  otherwise "course complete").

## Question quality bar

The bank must meet the bar in `.claude/agents/quiz-generator.md`: realistic
scenario with constraints, all options plausible and differing in one
meaningful dimension, every answer defensible from the sources, no trivia,
style from `exam.question_style`. If a question fails the bar or its answer
is not supported by the cited pages, skip it, tell the user, and do not
score it.
