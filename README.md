# studit

A reusable Claude Code setup for learning any subject from its source
documents (course slides, books, study guides), with optional exam
preparation. There is no application code: the engine is `CLAUDE.md`, skills,
sub-agents, templates, and one extraction script. Course material is private
data that lives in `.courses/<slug>/` and is never committed here.

Design and rationale: [specs/](specs/).

## Requirements

- Claude Code
- Python 3 with `pypdf` (`pip install pypdf`)
- Text-based PDFs (scanned books need OCR first)

## Start a new course

Open Claude Code in this repo, then:

1. `/add-course <slug>` creates `.courses/<slug>/docs/` and selects the
   course for this conversation.
2. Copy your PDFs into `.courses/<slug>/docs/`.
3. `/init-course` asks a few questions (name, audience, source roles,
   optional exam), extracts the PDFs, proposes units and a build plan for you
   to confirm, then builds a cited knowledge base. Large sources (≳ 300
   pages) use parallel distiller agents; small ones use a thin KB or plain
   raw-text search.
4. `/study` to work through unit 1.

In a new conversation, select the course first: type `/use <slug>` (or just
"use <slug>"). Selection is per conversation; there is no global active
course.

## Skills

| Command | What it does |
|---|---|
| `/use <slug>` | Select an existing course for this conversation (routed by `CLAUDE.md`, no skill file) |
| `/add-course <slug>` | Create an empty course workspace and select it |
| `/init-course` | Configure the course, write its curriculum and build plan, build the KB; re-run to rebuild only the KB |
| `/study [unit]` | Companion while you work through a unit; wrap-up when you finish |
| `/quiz [unit\|domain]` | Questions one at a time; passing marks the unit complete |
| `/exam-prep` | Exam overview, domain walkthroughs, drills, timed sets, readiness call (exam courses only) |
| `/progress` | Where you are and the one next action |

## Layout

```
CLAUDE.md                        # generic orchestration and rules
.claude/skills/<name>/SKILL.md   # the workflows above
.claude/agents/                  # kb-distiller, quiz-generator (batch work)
tools/extract_pdfs.py            # PDFs → raw/<source>/pages-NNNN-NNNN.txt
templates/                       # course.json, CURRICULUM, BUILD-*, kb INDEX, state files
.courses/<slug>/                 # one per course, ignored by Git
  course.json  docs/  raw/  kb/  CURRICULUM.md  BUILD-PLAN.md  BUILD-NOTES.md  BUILD-REPORT.md  state/
```

## Back up your courses

`.courses/` is ignored by Git, and a large KB build takes many agent runs.
Back each course workspace up privately (for example its own private Git
repository). `kb/`, `state/`, and `CURRICULUM.md` are the valuable parts;
`docs/` and `raw/` can be re-derived. The KB is a close derivative of
copyrighted sources: never push it to a shared or public repository.
