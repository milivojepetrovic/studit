# Knowledge Base Build — Spec

How course PDFs become a cited, topic-organized knowledge base. Runs once per
course, in a dedicated build session (a cheaper model such as Sonnet is
fine for the distillation agents; the orchestrating session verifies).

## 1. Pipeline overview

```
<course>/docs/*.pdf
   │  tools/extract_pdfs.py  (deterministic, seconds)
   ▼
<course>/raw/<source-slug>/pages-NNNN-NNNN.txt   ("=== PAGE N ===" markers)
   │  /init-course: TOC scan → BUILD-PLAN.md (page ranges → KB files)
   ▼
kb-distiller sub-agents, in waves, ≤ ~4 concurrent
   ▼
<course>/kb/**.md  (every section cites source pages)
   │  verification pass (orchestrator)
   ▼
kb/INDEX.md rewritten + BUILD-REPORT.md
```

## 2. Source configuration — `<course>/course.json`

```json
{
  "name": "<course name>",
  "audience": "experienced practitioner",
  "sources": [
    { "file": "<slides>.pdf",    "slug": "course-slides",  "roles": ["primary"], "version": "v38, 2026-05" },
    { "file": "<guide>.pdf",     "slug": "study-guide",    "roles": ["clarifying", "exam"] }
  ],
  "exam": {
    "name": "<exam code/name>",
    "domains": [ { "id": "D1", "name": "<domain>", "weight": 26 } ],
    "pass_mark_pct": 75,
    "question_style": "long scenario, 4–5 plausible options, single or select-TWO/THREE"
  }
}
```
`exam` is optional (omit when not applicable).

## 3. Extraction — `tools/extract_pdfs.py`

Requirements (reference implementation used `pypdf`):
- Read `<course>/course.json`; for each source, extract every page's text.
- Resolve each source's `file` relative to `<course>/docs/`.
- Write 50-page chunks: `<course>/raw/<source-slug>/pages-NNNN-NNNN.txt` (zero-padded,
  1-based, inclusive) — small enough to read in one tool call.
- Precede each page with `=== PAGE N ===` (N = PDF page index, 1-based —
  the number the user sees in a PDF viewer, so citations are openable).
- Normalize whitespace (collapse runs of spaces/tabs; ≤ 2 consecutive
  newlines). On a per-page extraction error, write
  `[extraction error: …]` and continue — never abort the document.
- Fail clearly if a configured file is missing. Safe to re-run (overwrites).
- Print `<slug>: <N> pages -> <dir>` per source.
- Optional: flag pages with < ~20 chars of text as likely image-only
  (diagrams, scans) into `raw/<source-slug>/EMPTY-PAGES.txt` — these were the main
  extraction loss in the reference build. Scanned books need OCR first.

## 4. Build plan — `<course>/BUILD-PLAN.md` (produced by first /init-course)

Contents:
- **Source table**: slug, page count, role.
- **Unit → page range → KB area** table for the primary source.
- **Clarifying-source map**: which page ranges hold per-topic material
  (cheat sheets, comparisons) to merge into which areas — or "grep the topic
  name within pp. X–Y".
- **Exam map**: overview pages, per-domain pages, comparisons pages.
- **Cross-source areas**: topics with no own unit but assembled from several
  places (reference example: disaster recovery = guide comparison pages +
  backup material from several chapters).

All ranges are found by grep and are **approximate: each assignment must
verify its range by reading the first/last page before distilling**
(boundaries were off by 1–2 pages in practice).

## 5. KB layout

```
kb/
  INDEX.md                     # status line (NOT YET BUILT / BUILT date), map, one line per file
  areas/<area>/NN-<topic>.md   # one folder per unit's KB area (+ cross-source areas)
  exam/                        # only if an exam source exists
    overview.md                # format, domains/weights, scoring, time strategy
    domain-<n>.md              # per-domain walkthroughs → pointers into areas/
    comparisons.md             # "X vs Y" decision tables with "pick X when…" rules
```
Topic lives **where the primary source teaches it**; other areas
cross-reference instead of duplicating.

## 6. `kb-distiller` rules (the quality bar)

- **Faithful**: distill and reorganize; no facts, numbers or limits not in
  the text. Model knowledge may repair extraction artifacts (broken words,
  ligatures, garbled tables) but never add claims.
- **Cite**: each major section ends with `> Sources: <slug> pp. N–M`.
- **Dense**: bullet-first, markdown tables kept; drop boilerplate,
  headers/footers, course housekeeping, link dumps. A study reference, not a
  transcript. Don't paste large verbatim passages (copyright).
- **Area files** start with `## Exam angle` (if an exam exists) — what the
  exam tests: decision boundaries, limits, gotchas, when-to-choose-over-
  alternatives. Merge primary + clarifying material for the same topic.
- **Size**: ≤ ~400 lines per file; split along the source's own subtopics.
- **Do not delegate** to further sub-agents (see lessons).
- **Final message**: files written (one line each) + anything assigned but
  NOT covered (missing/garbled/absent) — never silently skip. Claims of
  "absent from sources" must state the grep used.

## 7. Orchestration

- Waves (each wave's assignments are independent):
  1. **Areas** — one agent per unit area (+ cross-source areas), in batches.
  2. **Exam** — overview; domain walkthroughs (one agent); comparisons.
- Each assignment prompt includes: exact raw files + page ranges, exact
  output paths, purpose of the files, neighbouring areas (to cross-reference,
  not duplicate), and a reminder of the distiller rules.
- Keep `BUILD-NOTES.md` as a running log: per-agent completion, its
  "could not cover" list, and any VERIFY/FIX items for the verification pass.
- Agents must be **resumable**: if interrupted (machine sleep, stall),
  resume the same agent from its transcript; on resume it first checks its
  already-written files for truncation.

## 8. Verification pass (mandatory)

1. **Coverage**: every unit area populated; exam files complete when an
   exam is configured.
2. **Orphan sweep**: content on pages that fall between two areas' ranges,
   or belong topically to another area than the one whose range they sit in.
   (Reference build: a database topic sat inside the data-engineering
   chapter's pages; neither agent wrote it.)
3. **Cross-check "absent" claims**: whole-corpus grep before accepting any
   "not in the sources" claim. (Reference build: two such claims were wrong
   — the topic was taught in another chapter.)
4. **Overlaps**: where two areas cover the same topic, ensure they
   cross-reference and don't contradict.
5. **Citation spot-checks**: 2–3 per wave — open the cited raw pages and
   confirm the claim is there.
6. **Source conflicts**: when sources disagree (e.g. an older study guide
   vs. newer slides), keep the newer/primary one and note the dropped claim
   in-file.
7. Rewrite `kb/INDEX.md` (status → BUILT + date, one line per file) and
   write `BUILD-REPORT.md`: what was built (counts), verification performed,
   **known source omissions** (topics absent from all sources — flagged
   inline, not filled), deliberately skipped material, build incidents.

## 9. Lessons learned from the reference build

- ~29 agent runs for ~2,000 pages → 171 files, ~28,700 lines, one day.
  Worth it at that size; overkill below ~300 pages (use raw grep or a thin KB).
- Diagram-only slides lose content (e.g. a policy-evaluation flowchart
  page had no text). For small critical omissions, read the PDF page directly
  (image), sparingly — it's token-expensive.
- Primary-source chapter boundaries don't match topic ownership; expect
  orphans and plan the orphan sweep.
- Background child agents spawned by distillers partially failed → forbid
  sub-delegation.
- Long runs get interrupted; resumability and truncation checks are required.
- Distillers mis-state "not covered anywhere"; verify with grep.
- Sources date; record each source's version/date in `course.json` and
  BUILD-REPORT so staleness vs. the current exam is visible.
