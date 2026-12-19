# Workflows, Agents, State & Templates — Spec

Course data lives under `.courses/<slug>/` (see `01-SPEC.md` §5). Course
paths in this document are relative to the selected course workspace. Every
course-specific skill first resolves the course selected for the current
conversation; it never uses a shared global active-course file.

---

## 1. CLAUDE.md (engine, generic)

Must contain:
- **What this is**: a source-grounded study companion; course data in
  `.courses/<slug>/`.
- **Session start**: if the conversation has no selected course, ask the
  user to run `/use <slug>` or `/add-course <slug>`; do not guess from a global
  setting. Then read the selected course's `CURRICULUM.md`,
  `state/progress.md`, and `state/quiz-log.md`. If it has no `course.json`
  or curriculum yet, recommend `/init-course`.
  If `state/progress.md` is missing, recreate it from CURRICULUM.md (format
  §4). If `kb/INDEX.md` says NOT YET BUILT, recommend `/init-course`. With no
  direction from the user, behave like `/progress`.
- **The flow** (unit-led Phase A / optional exam-led Phase B) and the
  next-action priority: first unit not yet `[q]`, then Phase B after all
  units are `[q]`; if there is no exam and all units are complete, say so.
- **Skill list** with one line each.
- **Grounding rules** (01-SPEC §6) and **interaction style** (§7).
- **State conventions**: progress only in the selected course's `state/`;
  `CURRICULUM.md` and engine files are never edited to record progress;
  append a Session-log line at natural stopping points.

---

## 2. Skills

Standalone skill files use `.claude/skills/<name>/SKILL.md` with frontmatter
`name` + `description` (the description must say when to use it — it drives
auto-invocation). `/study`, `/quiz`, and `/exam-prep` update learning state
and append a Session-log line. `/use` and `/progress` are read-only.
`/add-course` creates a workspace, while `/init-course` creates or rebuilds
course artifacts as described below.

### /use <slug> (specified in this workflow; no standalone skill file)
Select an existing course for this conversation without changing its files.
1. Accept only a single course slug, not an arbitrary path. List available
   workspaces under `.courses/` when no slug is given and ask the user to
   choose one. If none exist, recommend `/add-course`. If the supplied slug is
   not present, report the available slugs and do not change the current
   selection.
2. Verify that the course folder exists. If it is not initialized yet,
   select it and direct the user to `/init-course`. If initialized, verify that
   `course.json` and `CURRICULUM.md` exist; if either is missing, report the
   inconsistency and do not silently initialize or overwrite it.
3. Set the selected course in the current conversation context and confirm
   its display name (when available) and slug. Do not write a global
   selector file, modify course state, or affect the selection in another
   conversation.

### /add-course <slug>
Create a new, empty course workspace and select it for the current
conversation. This skill does not copy, inspect, or process source documents.
1. Accept a single filesystem-safe slug. If it is already present, report
   the collision and do not modify that workspace.
2. Create `.courses/<slug>/docs/` and select the new workspace in the current
   conversation. Tell the user to place course documents in `docs/`, then
   run `/init-course`.
3. Do not create configuration, curriculum, KB, progress, or quiz state;
   those are initialized by `/init-course`.

### /init-course
Initialize the selected course from documents already placed in its `docs/`.
1. Require a selected course and verify its `docs/` contains supported
   source files. If not, explain what is missing and make no changes.
2. On first initialization, interview one question at a time for course
   name, audience level, source roles, and optional exam settings. Write
   `course.json`, extract the PDFs, then read the documents to propose units,
   source page ranges, and KB areas; confirm the curriculum and build plan
   with the user.
3. Create `CURRICULUM.md`, `BUILD-PLAN.md`, `kb/INDEX.md`, and initial
   progress, quiz-log, and quiz-bank state. Build the KB using the full or
   lightweight path in 02-KB-BUILD.md. Do not mark the KB as built unless
   verification finishes.
4. On re-initialization, explain that the existing `kb/` will be replaced
   and get confirmation before proceeding. Rebuild only the KB: preserve
   `course.json`, `CURRICULUM.md`, `BUILD-PLAN.md`, progress, quiz history,
   and other user data. Refresh extraction/build artifacts as needed. Use
   the existing curriculum and build plan unless the user separately asks
   to revise them.
5. To avoid destroying the last usable KB on a failed build, prepare and
   verify the replacement before removing the old `kb/`. Replace only that
   directory; never delete docs or study state. If sources or configuration
   changed such that the existing plan no longer fits, warn that the
   preserved curriculum may be stale and ask whether to revise it separately.

### /study [unit]
Companion while the user consumes a unit. **Claude does not lecture the unit.**
- Setup: unit = argument or first non-`[q]` unit. State in one line which
  unit is being studied.
- **Mode 1 — Companion**: answer each question from the unit's KB area
  first, clarifying-source detail for limits/gotchas/comparisons, raw grep
  as fallback; cite `(slug p. N)`. Give
  proactive pointers ("the guide's sheet on this, pp. N–M, has limits the
  course skips"). Tight answers; depth on request.
- **Mode 2 — Wrap-up** (user says they finished): (1) exam-angle recap —
  distilled checklist of decision boundaries, limits, gotchas, with pages;
  not a re-teach; (2) quick check — 3–5 conversational questions, one at a
  time; (3) mark unit `[s]` unless it is already `[q]`, log, and recommend
  `/quiz`. Revisiting a completed unit must not erase its `[q]` status.

### /quiz [unit|domain]
- Scope: argument, default = most recent `[s]` unit. Default 8 questions.
- Use an unused bank in the selected course's `state/quiz-bank/` matching
  the scope, else launch
  `quiz-generator` (selected workspace, scope, KB files, count, past banks
  to avoid).
- Choose a fresh unused bank for retakes; never repeat questions already
  seen when another bank can be generated.
- One question at a time; never reveal before the user commits. After each:
  correct/incorrect, why, why each distractor is wrong, citations.
- Score, one-line read, append `quiz-log.md`, mark bank used.
- Pass (≥ pass mark, no fundamental misses) → unit `[q]`; else leave it at
  `[s]` so the user can study and retake it. A failed retake does not erase
  an existing `[q]` status.
- Quality bar: realistic scenario with constraints; options all plausible,
  differing in one meaningful dimension; answer defensible from sources; no
  trivia. Style from the selected course's
  `course.json → exam.question_style`.

### /exam-prep  (Phase B, only if the selected course has an exam)
- Gate: all units `[q]`; otherwise say what's missing and let the user
  decide.
- Items: **exam-overview** (format, weights, scoring, time strategy);
  **domain-N walkthrough** (task statements, key scenarios, links back to
  units and weak spots from quiz history, 10-question domain quiz);
  **comparisons-drill** (one-line scenario → user picks + why);
  **timed-question-sets** (default 15 mixed questions,
  exam pace, domain-weighted, no feedback until the end, then review misses).
- Readiness call: per-domain score trend vs. pass mark; be direct about
  readiness and what to fix first. Update checkboxes + log.

### /progress  (read-only)
Report briefly: phase; units `[q]` / `[s]` / position ("unit 5 of 15");
recent quiz trend; KB build status. Recommend **one** next action with a
one-line why, using the next-action priority. If all units are complete and
there is no exam, report that the course is complete with no required next
step.

---

## 3. Sub-agents (`.claude/agents/`)

### kb-distiller
`tools: Read, Grep, Glob, Write`. Rules: see 02-KB-BUILD.md §6.

### quiz-generator
`tools: Read, Grep, Glob, Write`. Input: scope, count, KB files / raw
locations, past banks to avoid. Process: read KB (grep raw for detail), read
past banks, write questions in the exam's real style (scenario with
constraints, plausible distractors, multi-response marked "(Select TWO)"),
every answer and distractor rejection defensible with page citations.
Writes `<course>/state/quiz-bank/<scope>-<NNN>.md` (next free NNN) in the
bank format (§4). Final message: path, count, one-line concept list —
nothing else (it's data for the calling session).

---

## 4. State file formats (selected course's `state/`)

### progress.md
```markdown
# Progress (session state)

Unit status: `[ ]` not started · `[s]` studied · `[q]` quizzed OK.

## Phase A — unit status
- [ ] 1 <Unit name>
...

## Phase B — item status
- [ ] exam-overview
- [ ] domain-<n>-walkthrough   (one per exam domain)
- [ ] comparisons-drill
- [ ] timed-question-sets

## Session log
- YYYY-MM-DD — <what was done>
```

### quiz-log.md
`- YYYY-MM-DD — <scope> — <score>/<total> — bank file: state/quiz-bank/<file> — notes`

### quiz-bank/<scope>-<NNN>.md
```markdown
# Quiz Bank: <scope> (<count> questions)
Generated: DATE        <!-- literal placeholder; main session fills it -->
Used: no

## Q1 [single|multi-2|multi-3]
<scenario>

A. <option>
B. <option>
...

**Answer:** <letter(s)>
**Explanation:** <why correct; why each other option is wrong> (<slug> p. N)
**Tests:** <the concept/decision being tested>
```

---

## 5. Templates (`templates/`)

### CURRICULUM.md (created by first /init-course)
- Intro: static plan, no progress here; primary source leads; clarifying
  sources support.
- **Phase A — units** table: `# | Unit | <primary> pp. | KB area(s)`.
- **Phase B items** list (if exam).
- **Session state** section: how to recreate `state/` on first initialization
  (one status line per unit, all not started; empty quiz-log in its format).

### kb/INDEX.md (initial)
`**Status: NOT YET BUILT** — run `/init-course` to build the KB.` + target layout.

---

## 6. Reference instance (for testing the engine)

The original study build is a worked example to re-create as course #1:
- Sources: AWS SAP-C02 course slides (828 pp., primary) and Tutorials Dojo
  SAP-C02 guide (240 pp., clarifying + exam).
- 15 units (Identity & Federation … Other Services); unit 16 (exam prep)
  feeds Phase B.
- Exam: 4 domains weighted 26/29/25/20, ~75% pass bar, long-scenario
  single/multi-response questions.
