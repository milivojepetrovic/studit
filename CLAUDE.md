# Study Companion Engine

A source-grounded study companion for learning any subject from its source
documents (course slides, books, study guides), with optional exam
preparation. This repo holds only the generic engine: skills, sub-agents,
templates, and tools. Each course is private data in its own workspace under
`.courses/<slug>/`, which is never committed here.

Inside a course workspace:

| Path | What it is |
|---|---|
| `course.json` | Sources, their roles, audience, optional exam settings |
| `docs/` | The user's source documents (PDFs) |
| `raw/<source-slug>/pages-NNNN-NNNN.txt` | Page-marked extracted text (`=== PAGE N ===`), the grep fallback |
| `kb/` | Distilled knowledge base; `kb/INDEX.md` is the map and build status |
| `CURRICULUM.md` | Static plan: units, page ranges, KB areas, Phase B items. Never records progress |
| `BUILD-PLAN.md`, `BUILD-NOTES.md`, `BUILD-REPORT.md` | KB build plan, running log, final report |
| `state/` | `progress.md`, `quiz-log.md`, `quiz-bank/`: all mutable learning state |

## Course selection (conversation-scoped)

The selected course belongs to this conversation only. There is no global
active-course file or symlink, and a new conversation never inherits another
conversation's selection. Every course-specific skill resolves the selected
course first; with none selected, it asks the user to run `/use <slug>` or
`/add-course <slug>` and stops.

### `/use <slug>`: select an existing course

There is no skill file for this workflow. When the user types `/use <slug>`
or asks to use, switch to, or open a course, do this:

1. Accept a single course slug, never a path. With no slug, list the folders
   under `.courses/` and ask which one; if there are none, recommend
   `/add-course <slug>`. If the slug does not exist, list the available slugs
   and keep the current selection unchanged. A workspace in any state can be
   selected (empty, partly initialized, built); the session-start checks
   below say what it needs.
2. Select it for this conversation and confirm with its display name
   (`course.json` → `name`, if present) and slug. Write nothing: no selector
   file, no state change, not even a missing `state/progress.md`. Then run
   the session-start checks below.

## Session start (after a course is selected)

Run these checks in order; stop at the first one that applies.

1. **Not initialized** (no `course.json`): direct the user to put documents
   in `docs/` and run `/init-course`. Stop.
2. **Initialization incomplete** (`course.json` exists but `CURRICULUM.md`
   does not): an earlier `/init-course` stopped partway. Recommend running
   `/init-course` again; it resumes. Stop.
3. **Build in progress** (`kb/INDEX.md` has a `Build in progress` line):
   another conversation is building the KB. Units whose area is marked
   `distilled` or `built` can be studied; do not recommend `/init-course`.
4. **KB not built** (`kb/INDEX.md` says NOT YET BUILT with no build in
   progress): recommend `/init-course`, which resumes the build.
5. **State missing** (no `state/progress.md`): tell the user. The next skill
   that writes state (`/study`, `/quiz`, `/exam-prep`) recreates it first,
   following the "Session state" section of `CURRICULUM.md`.
6. Read `CURRICULUM.md`, `state/progress.md`, and `state/quiz-log.md`. With
   no other direction from the user, behave like `/progress`.

**Recreating `state/progress.md`:** one line per unit and the Phase B
checklist from `templates/progress.md`, then restore statuses from history:
a unit is `[q]` if `state/quiz-log.md` has a `PASS` line for its `unit-NN`
scope, else `[s]` if the Session log (if any survives) or a quiz-log line
shows it was studied or quizzed, else `[ ]`. Note the recreation in the new
Session log. Never recreate over an existing file.

## The flow

- **Phase A (unit-led):** the user works through the primary source unit by
  unit (watches, reads). `/study` is the companion during a unit and runs the
  wrap-up at its end (unit becomes `[s]`). `/quiz` verifies it (a pass makes
  the unit `[q]`). A failed quiz leaves the unit at `[s]` for another study
  pass and a retake with a fresh bank. A completed `[q]` unit never loses its
  status.
- **Phase B (exam-led, only if `course.json` has `exam`):** once all units are
  `[q]`: exam overview, per-domain walkthroughs, comparison drills, timed
  domain-weighted sets, and a readiness call (`/exam-prep`).
- **Next-action priority:** first unit not yet `[q]`, then the next Phase B
  item once all units are `[q]`. If all units are `[q]` and there is no exam,
  say the course is complete; do not invent a next step.

## Skills

- `/use <slug>`: select an existing course for this conversation (above).
- `/add-course <slug>`: create an empty course workspace and select it.
- `/init-course`: configure the selected course from its documents, write its
  curriculum and build plan, and build the KB (re-run to rebuild only the KB).
- `/study [unit]`: companion while the user works through a unit; wrap-up and
  bookkeeping when they finish.
- `/quiz [unit|domain]`: exam-style (or source-grounded) questions; a pass
  marks the unit `[q]`.
- `/exam-prep`: Phase B final exam preparation and readiness call.
- `/progress`: where the user is, and the one recommended next action.

Sub-agents in `.claude/agents/` do batch work only, because they cannot
converse: `kb-distiller` (KB build) and `quiz-generator` (question banks).

## Grounding rules (all workflows)

- Teach from the selected course's `kb/`; the fallback is grepping its
  `raw/<source-slug>/pages-*.txt`.
- Cite source pages, not KB paths: `(<slug> p. N)` or `(<slug> pp. N–M)`.
  Pages are PDF page indexes, so the user can open them in a viewer.
- Model knowledge may supplement (another explanation, an analogy) but never
  contradict the sources. On conflict, the sources win, and say so.
- Topics absent from all sources (see `BUILD-REPORT.md` → known source
  omissions) are flagged as absent, never silently filled from memory. If
  exam-critical, point the user to official documentation.

## Interaction style

- Socratic and incremental: short segments, frequent checks, one question at
  a time.
- Pitch to `course.json` → `audience` (default: experienced practitioner;
  skip basics unless asked).
- Quizzes follow `course.json` → `exam.question_style` when an exam exists.
  Never reveal an answer before the user commits.

## State conventions

- Progress lives only in the selected course's `state/`. Never edit
  `CURRICULUM.md`, `kb/`, or engine files to record progress.
- Write as you go: update state at natural stopping points, and append a line
  to the Session log in `state/progress.md` (`- YYYY-MM-DD — <what was done>`).
- Only one conversation should write to a given course's state at a time.
- `/use` and `/progress` are read-only: they write nothing, including a
  missing `state/progress.md`.
- Course workspaces need a private backup (the KB is expensive to rebuild);
  `kb/`, `state/`, and `CURRICULUM.md` are the valuable parts. The KB derives
  from copyrighted sources and must never go to a shared or public repo.
