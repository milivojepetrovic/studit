# KB build procedure (used by /init-course)

Paths are relative to the course workspace. `<kb>` is `kb/` on a first
build and `kb.next/` on a rebuild.

## Layout to produce

```
<kb>/
  INDEX.md                     # status line, area status, one line per file
  areas/<area>/NN-<topic>.md   # one folder per unit's KB area (+ cross-source areas)
  exam/                        # only if course.json has "exam"
    overview.md                # format, domains/weights, scoring, time strategy
    domain-<n>.md              # per domain (n = position in course.json) → pointers into areas/
    comparisons.md             # "X vs Y" decision tables with "pick X when…" rules
```

A topic lives where the primary source teaches it; other areas cross-reference.

## Waves

Launch `kb-distiller` agents with the Agent tool
(`subagent_type: kb-distiller`), **at most ~4 at a time**, one assignment per
agent. Assignments within a wave are independent.

1. **Areas:** one agent per unit area, plus one per cross-source area, in
   batches of ≤ 4. A large unit (≳ 150 pages) may be split into two agents
   with disjoint output files.
2. **Exam** (only with an exam): `overview.md`; all `domain-<n>.md` files
   (one agent); `comparisons.md`. Domain files point back into `areas/`
   instead of re-distilling, so this wave runs after wave 1.

Thin path: the same rules with 1–3 agents, each owning several areas. With
an exam, the exam files go to one more agent, started only after all area
agents have finished, so the domain files can point into existing areas.

On a resumed build, skip assignments that `BUILD-NOTES.md` records as
complete and whose files exist; re-run the rest (the distiller checks any
files it finds for truncation).

## Assignment prompt (one per agent)

Each prompt contains, in this order:

1. Workspace: `.courses/<slug>/`, and that `course.json` has the sources,
   roles, audience, and whether an exam exists.
2. Inputs: the exact raw files and page ranges, per source, from
   `BUILD-PLAN.md`; clarifying-source ranges or "grep `<term>` within
   pp. X–Y".
3. Outputs: the exact file paths under `<kb>/` and what each file is for.
4. Neighbours: the adjacent and overlapping areas with their topics, to
   cross-reference rather than duplicate.
5. Known hazards from `BUILD-PLAN.md` / `BUILD-NOTES.md` for this range
   (image-only pages, topics expected elsewhere).
6. "Follow your agent rules: verify the range first, cite every section,
   exam-angle (or key-points) section first, ≤ 400 lines per file, no
   sub-delegation, final message in the FILES / RANGE / NOT COVERED /
   ORPHANS shape."

## While agents run

- After each agent finishes, append to `BUILD-NOTES.md`: area, files and
  line counts, range adjustments, its NOT COVERED and ORPHANS lists, and any
  VERIFY/FIX items for the verification pass.
- First build only: mark the area `distilled` in `kb/INDEX.md` and tell the
  user it can be studied now.
- **Interrupted agent** (machine sleep, stall, error): resume the same agent
  from its transcript (SendMessage to its id) rather than starting over. Its
  rules make it check its already-written files for truncation first. If it
  cannot be resumed, start a fresh agent with the same assignment; it will
  find and check the existing files.
- Spot-check 2–3 citations per wave as it completes (see step 5 below).

## Verification pass (mandatory, done by you, not an agent)

1. **Coverage.** Every unit area in `CURRICULUM.md` has a populated
   `<kb>/areas/<area>/`; with an exam, `overview.md`, every
   `domain-<n>.md`, and `comparisons.md` exist and are complete.
2. **Orphan sweep.** Check pages that fall between two areas' ranges, and the
   ORPHANS lists: content sitting in one area's pages that belongs to
   another. Distill each orphan into the owning area (yourself or a small
   follow-up agent).
3. **"Absent" claims.** Before accepting any "not in the sources" claim, grep
   the whole corpus (`raw/*/pages-*.txt`) for the topic and its synonyms.
   Topics are often taught in another unit's range.
4. **Overlaps.** Where two areas cover the same topic, make sure they
   cross-reference each other and do not contradict.
5. **Citation spot-checks.** 2–3 per wave: open the cited raw pages and
   confirm the claim is there. Fix or flag misses.
6. **Source conflicts.** Where sources disagree (e.g. an older guide vs. newer
   slides), keep the newer or primary claim and note the dropped one in the
   file.
7. **Image-only pages.** For small, critical gaps from `EMPTY-PAGES.txt`, read
   the PDF page directly (Read on `docs/<file>.pdf` with `pages`), sparingly;
   it is token-expensive.
8. **Finish.** Rewrite `<kb>/INDEX.md`: status `**Status: BUILT**
   (YYYY-MM-DD)`, no `Build in progress` line, every area `built`, one line
   per file. Write
   `BUILD-REPORT.md` from `templates/BUILD-REPORT.md`: counts, the
   verification you did, known source omissions (flagged inline, not
   filled), deliberately skipped material, image-only losses, incidents, and
   each source's version/date so staleness is visible.

## Lessons this procedure encodes

- Primary-source chapter boundaries do not match topic ownership: expect
  orphans, and do the orphan sweep.
- Distillers mis-state "not covered anywhere": verify with grep.
- Sub-agents spawned by distillers partly failed: distillers never delegate.
- Long runs get interrupted: resume, and check for truncation.
- Diagram-only pages lose content: record them; read the PDF only for
  critical gaps.
- Below ~300 pages, full fan-out is overkill: use the thin or raw-only path.
