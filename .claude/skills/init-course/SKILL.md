---
name: init-course
description: Use when the selected course has documents in its docs/ but no course.json, curriculum, or knowledge base yet, when kb/INDEX.md says NOT YET BUILT, or when the user wants to rebuild a course's knowledge base after sources or distillation rules change.
---

# Init Course

Turn the documents in the selected course's `docs/` into a configured course:
`course.json`, `CURRICULUM.md`, `BUILD-PLAN.md`, initial `state/`, and a
verified knowledge base in `kb/`. On a re-run, rebuild only the KB.

All paths below are relative to the selected workspace `.courses/<slug>/`.
Engine files: templates in `templates/`, extractor `tools/extract_pdfs.py`.

## 0. Preconditions

- A course must be selected in this conversation. If none is, ask the user to
  run `/use <slug>` or `/add-course <slug>` and stop.
- `docs/` must contain at least one `.pdf`. If it does not, say what is
  missing (the folder path, PDFs only) and change nothing.
- If `kb/INDEX.md` has a `Build in progress` line that another conversation
  may own, ask the user whether that build is still running. If it is, stop;
  two builds of one course must not run at once.
- Pick the mode:

| Workspace state | Mode |
|---|---|
| No `course.json` | **First initialization**: section 1 |
| `course.json` but no `CURRICULUM.md` | **Resume first initialization**: re-run section 1a's extraction if `raw/` is missing or incomplete, then continue from 1b, using the existing `course.json` (confirm it with the user instead of re-interviewing) |
| `CURRICULUM.md` exists, `kb/INDEX.md` missing or NOT YET BUILT | **Resume first build**: create any missing 1c files, then section 3 from the first area that is not `distilled` or `built` (BUILD-NOTES.md says which agents finished) |
| `kb/INDEX.md` says BUILT | **Re-initialization**: section 2 |
| `CURRICULUM.md` without `course.json` | Report the inconsistency and ask the user how to proceed before writing anything |

## 1. First initialization

### 1a. Interview, one question at a time

Skim each PDF's first pages (Read with `pages`) so you can propose answers
instead of asking open questions. Then confirm, one question per message:

1. **Course name** (display name).
2. **Audience level** (default "experienced practitioner").
3. **Sources:** for each PDF, a slug (short, lowercase, hyphenated), its
   roles, and its version/date if the document shows one. Roles: `primary`
   (sets the teaching order), `clarifying` (cheat sheets, limits,
   comparisons), `exam` (exam format and domains). Exactly one source is
   `primary`; a source may hold several roles.
4. **Exam:** is there a target exam? If yes: name, domains with ids and
   weights (weights sum to 100), pass mark %, and, if known, duration in
   minutes and question count. Propose values found in the `exam` source.
   Then the question style, in one line (e.g. "long scenario, 4–5 plausible
   options, single or select-TWO/THREE"), taken from the exam source's sample
   questions when it has them.

Write `course.json` in the shape of `templates/course.json` (omit `exam`
entirely when there is none). Run:

```bash
python3 tools/extract_pdfs.py .courses/<slug>
```

If it fails, report its error and stop. Note any `raw/*/EMPTY-PAGES.txt`; a
source that is mostly empty is probably scanned and needs OCR first. Say so
and stop if that source is the primary one.

### 1b. Propose the plan

Read the primary source's table of contents (and chapter headings, by
grepping `raw/<primary>/`) to propose:

- **Units** in teaching order with primary page ranges, each mapped to one or
  more KB areas (lowercase, hyphenated). Pages that are not a unit (front
  matter, an exam-prep chapter) are noted, not dropped silently.
- **Clarifying-source map**, **cross-source areas**, and the **exam map**, as
  laid out in `templates/BUILD-PLAN.md`.
- **Build path** from the total page count of all sources:
  - ≳ 300 pages: **full** fan-out (see [kb-build.md](kb-build.md)).
  - smaller: **thin** (1–3 distiller agents). Without an exam, also offer
    **raw-only** (no distillation; `kb/INDEX.md` maps each unit to its raw
    page ranges, and the skills grep `raw/`). With an exam, raw-only is not
    offered: `/exam-prep` needs the `kb/exam/` files.

Present the units table first and get the user's confirmation or changes,
then the rest of the build plan. Ranges are approximate; say so.

### 1c. Write the course files

From the confirmed plan, using the templates (fill every `{{…}}`, drop the
exam sections when there is no exam):

- `CURRICULUM.md` ← `templates/CURRICULUM.md`
- `BUILD-PLAN.md` ← `templates/BUILD-PLAN.md`
- `kb/INDEX.md` ← `templates/kb-INDEX.md` (status NOT YET BUILT, one
  `pending` line per area)
- `state/progress.md` ← `templates/progress.md` (one line per unit; one
  `domain-<n>-walkthrough` line per exam domain, numbered by its position in
  `course.json`; Phase B section omitted without an exam)
- `state/quiz-log.md` ← `templates/quiz-log.md`
- `state/quiz-bank/` (empty)
- `BUILD-NOTES.md` ← `templates/BUILD-NOTES.md`

Write `- YYYY-MM-DD — course initialized` as the first Session log line.
Then build the KB (section 3).

## 2. Re-initialization (rebuild the KB only)

1. Explain that the existing `kb/` will be replaced, and that `course.json`,
   `CURRICULUM.md`, `BUILD-PLAN.md`, `state/` (progress, quiz history,
   banks), and `docs/` are kept. Get explicit confirmation before continuing.
2. Check for drift: PDFs in `docs/` missing from `course.json`, configured
   files that are gone, or a primary page count that differs from
   `BUILD-PLAN.md`. If the preserved curriculum no longer fits, warn that it
   may be stale and ask whether to revise the curriculum and build plan
   separately first. Otherwise use them as they are. Rebuild with the same
   path as before, unless the user asks to change it.
3. Re-run the extractor (it refreshes `raw/`).
4. Build into `kb.next/` instead of `kb/` (section 3, with every output path
   rooted at `kb.next/`). The old `kb/` stays usable throughout.
5. Only after verification passes: remove `kb/`, rename `kb.next/` to `kb/`.
   Never touch `docs/` or `state/`. If the build or verification fails,
   leave `kb/` as it was and report what failed; `kb.next/` stays for
   inspection.
6. Append `- YYYY-MM-DD — KB rebuilt` to the Session log.

## 3. Build the KB

Follow [kb-build.md](kb-build.md): waves of `kb-distiller` agents, the
running log in `BUILD-NOTES.md`, and the mandatory verification pass.

- **Build marker.** When the build starts, put
  `Build in progress (started YYYY-MM-DD)` on the line under the status line
  of `kb/INDEX.md` (on a rebuild, of the old `kb/INDEX.md`, which stays
  otherwise unchanged). Remove it when the build finishes or is abandoned.
  Other conversations read it and do not start a second build.
- **Studying can start early.** As each area's files land, mark that area
  `distilled` in `kb/INDEX.md` (on a first build) and tell the user that unit
  can be studied now, in another conversation (`/use <slug>`, then
  `/study <unit>`), while the build continues.
- **Status line.** Set `**Status: BUILT** (YYYY-MM-DD)` in `kb/INDEX.md` only
  after the verification pass finishes. A partial or unverified build stays
  NOT YET BUILT, with per-area statuses.
- **Raw-only path** (courses without an exam): skip the agents. Write
  `kb/INDEX.md` with the status line `**Status: BUILT (raw-only)**
  (YYYY-MM-DD)` and, per unit, an area line marked `raw-only` that lists the
  raw files and page ranges to grep. Record this in `BUILD-REPORT.md`. The
  skills treat a `raw-only` area as usable and work from those ranges.

## 4. Close out

Report: sources and page counts, the units, the build path, KB status, and
the known source omissions from `BUILD-REPORT.md`. Remind the user the
workspace needs a private backup (the KB is expensive to rebuild). Recommend
`/study` for unit 1.
