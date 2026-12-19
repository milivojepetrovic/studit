# Study Companion — Product & Architecture Spec

A reusable Claude Code setup (no application code) for mastering any subject
that has a body of source documents and optionally an exam. Generalized from a
working SAP-C02 study build.

Spec files:
- `01-SPEC.md` — this file: goals, concepts, architecture, repo layout, git policy, design decisions.
- `02-KB-BUILD.md` — ingestion + knowledge-base distillation pipeline, with lessons learned.
- `03-WORKFLOWS.md` — skills, sub-agents, state-file formats, templates, CLAUDE.md.

## 1. Goals

1. **Learn a subject from its sources** (course, book, study guide) with
   Claude as a grounded companion — not a lecturer.
2. **Check understanding** with unit quizzes and, optionally, exam-style
   preparation.
3. **Be resumable**: every session continues from files, never from memory.
4. **Be reusable**: one engine, any course. Course material is data, never
   committed to the engine repo.
5. **Be cheap to start**: create a course workspace, add source documents,
   initialize its knowledge base, then begin studying with minimal setup.

## 2. Core concepts (generic vocabulary)

| Concept | Meaning | SAP-C02 instance (reference) |
|---|---|---|
| **Source** | A document in the course workspace, with a slug and a role | slides (828 pp.), Tutorials Dojo guide (240 pp.) |
| **Source role** | `primary` (teaching order), `clarifying` (cheat sheets, limits), `exam` (exam format/domains) | slides=primary, TD=clarifying+exam |
| **Unit** | One study step in the primary source's order; maps to ≥1 KB area | 15 course chapters |
| **KB area** | A folder of distilled notes for one topic | `kb/services/storage/` |
| **Phase A** | Unit-led study and quizzes | course units |
| **Phase B** | Exam-led final preparation by exam domain | SAP-C02 domains D1–D4 |

Exam support is optional. Without an exam, `/quiz` uses a generic
source-grounded question style and Phase B is omitted.

## 3. Learning flow

**Phase A — unit-led.** The user consumes the primary source unit by unit
(e.g. watches a video chapter). `/study` answers questions grounded in the KB,
then runs a wrap-up (recap, quick check, bookkeeping → unit `[s]`). `/quiz`
verifies the unit (pass → `[q]`). A failed quiz leaves the unit at `[s]`;
the user can study again and retake it with a fresh question bank. Revisiting
a `[q]` unit does not erase its completed status.

**Phase B — exam-led** (only if the course has an exam). Entered when all
units are `[q]`: exam overview, per-domain walkthroughs, comparison drills,
timed domain-weighted question sets, readiness call (`/exam-prep`).

**Next-action priority** (used by `/progress` and every skill's close-out):
first unit not yet `[q]` > next Phase B item after all units are `[q]`. If
all units are complete and no exam is configured, report that the course is
complete rather than inventing a required next step.

## 4. Architecture

Claude Code primitives only:

- **Knowledge base (`kb/`)** — sources distilled once into topic-organized
  markdown with page citations. Built by a separate build session that fans
  out `kb-distiller` sub-agents (see `02-KB-BUILD.md`). `kb/INDEX.md` is the
  map. Raw page-marked text stays alongside as the grep-able fallback layer.
- **Skills** — the interactive workflows the main conversation adopts
  (`/add-course`, `/init-course`, `/use`, `/study`, `/quiz`, `/exam-prep`,
  `/progress`).
  Interactive work stays in the main conversation because
  sub-agents are one-shot and cannot converse with the user.
- **Sub-agents** — non-interactive batch work only: `kb-distiller` (KB build)
  and `quiz-generator` (question banks, keeps the main context clean).
- **Curriculum (`CURRICULUM.md`)** — the static plan for one course: units
  and optional Phase B items. Never records progress.
- **State (`state/`)** — human-readable markdown: `progress.md`,
  `quiz-log.md`, `quiz-bank/`. Recreatable from CURRICULUM.md.
- **Orchestration (`CLAUDE.md`)** — routing, grounding rules, state
  conventions; course-agnostic, resolves the conversation's selected course
  workspace before invoking a course-specific skill.

## 5. Repo layout — engine vs. course workspace

Decision: **docs and the knowledge base are course data and are never
committed to the engine repo.** The engine contains no course-specific text
(no course names, chapter numbers, page ranges, or file names).

```
<engine repo>/                    # committed, shareable
  CLAUDE.md                       # generic orchestration, routes into .courses/<slug>/
  README.md                       # how to start a new course
  .claude/skills/<name>/SKILL.md  # add-course, init-course, study, quiz, exam-prep, progress
  .claude/agents/                 # kb-distiller.md, quiz-generator.md
  tools/extract_pdfs.py           # config-driven (takes a course workspace path)
  templates/                      # CURRICULUM, BUILD-PLAN, and state files
  .gitignore                      # .claude/ and .courses/

  .courses/<slug>/                # each course is private/user-managed data
    course.json                   # sources, roles, optional exam settings
    docs/                         # the PDFs
    raw/<source-slug>/pages-NNNN-NNNN.txt
    kb/                           # distilled KB + INDEX.md
    CURRICULUM.md                 # created by first /init-course
    BUILD-PLAN.md                 # page-range assignments for this course
    BUILD-NOTES.md, BUILD-REPORT.md
    state/                        # progress, quiz-log, quiz-bank/
```

- Course selection is **conversation-scoped**, not a shared global setting.
  `/use <slug>` validates and selects an existing workspace under `.courses/`
  for that conversation; it is specified in the workflow but has no standalone
  `.claude/skills/use/SKILL.md` file. `/add-course <slug>` creates a
  workspace and selects it immediately. `/init-course` initializes the
  selected course from its user-provided documents.
  Other study skills use that selection unless the user switches courses.
  A new conversation must select a course with `/use` or create one with
  `/add-course`; it must not infer the selection from another conversation.
  After `/add-course`, the user places documents in the course's `docs/` and
  runs `/init-course`.
- No shared active-course file or symlink is used: concurrent conversations
  cannot silently redirect one another. Only one conversation should write
  to a given course's state at a time to avoid conflicting updates.
- `.claude/` and `.courses/` are ignored by Git and remain local to the
  user's checkout; the Markdown specs describe their intended structure.
- **Backup:** each course workspace should be backed up privately.
  Building the KB is expensive (≈30 agent runs + hand fixes), so "not in
  the engine repo" must never mean "not backed up". Re-running `/init-course`
  replaces only the KB; curriculum and learning state are preserved.
- Inside a course workspace, `docs/` and `raw/` can stay untracked even in the private
  backup repo (re-derivable from the PDFs); `kb/`, `state/`, and
  `CURRICULUM.md` are the valuable parts.
- **Copyright:** sources are typically licensed for personal use and the KB
  is a close derivative — it must never land in a shared/public repo.

## 6. Grounding rules (all workflows)

- Teach from the selected course's KB; fallback is grepping its `raw/`.
- Cite **source pages**, not KB file paths: `(<slug> p. N)`. Source pages
  survive KB rebuilds; KB paths do not.
- Model knowledge may supplement (explain differently, give analogies) but
  never contradict sources; on conflict, sources win and say so.
- Known source omissions (topics absent from all sources) are flagged, never
  silently filled from model memory. If exam-critical, the user is pointed to
  official docs.

## 7. Interaction style

- Socratic and incremental: short segments, frequent checks, **one question
  at a time**.
- Audience level is a course setting (`course.json` → `audience`); default
  assumes an experienced practitioner — skip basics unless asked.
- Quizzes match the target exam's real style (from the `exam` source);
  never reveal an answer before the user commits.

## 8. Design decisions (carry over)

- **Distill once, reuse forever** — reading thousands of PDF pages per
  session isn't viable; the KB makes sessions cheap and greppable.
- **Skills for personas, sub-agents for batch work** — sub-agents can't hold
  a dialogue.
- **All state in markdown** — the user can read/edit everything; any session
  resumes from files.
- **Static plan vs. mutable state** — CURRICULUM.md never changes during
  study; only `state/` does.
- **Write as you go** — progress and quiz logs are updated at natural
  stopping points, so any interruption is resumable.

## 9. New vs. the reference build

Things the reference build lacked, to add in the new engine:

1. `/add-course` skill — creates an empty `.courses/<slug>/` workspace and selects
    it in the current conversation; the user supplies source documents in
    `docs/`.
2. `/init-course` skill — on first run, reads the selected course's documents, asks
    for necessary course settings, and creates its configuration, curriculum,
    build plan, initial state, and knowledge base. On re-initialization, it
    replaces only `kb/`; it preserves the curriculum and study state.
3. Config-driven extraction (no hard-coded file names).
4. `/use` skill — selects an existing course workspace for the current
    conversation without changing any course data. This is specified as a
    workflow; it does not require a separate skill file in this engine repo.
5. Lightweight path: for small sources (< ~300 pages) skip the distillation
   fan-out — grep the raw text directly, or build a thin KB with 1–3 agents.
6. Start-studying-immediately option: units can begin as soon as their own
   KB area exists; the KB build doesn't have to finish first.
