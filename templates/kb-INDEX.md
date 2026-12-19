# Knowledge Base Index: {{COURSE_NAME}}

**Status: NOT YET BUILT** — run `/init-course` to build the KB.

Distilled from the sources in `../docs/` (page-marked text in `../raw/`).
Every KB file cites source pages (`> Sources: <slug> pp. N–M`). If a topic is
thin here, grep `../raw/*/pages-*.txt` and read the matching pages.

## Area status

<!-- One line per KB area. Statuses: pending → distilled (files written,
usable for /study before the whole build is verified) → built (verified).
raw-only: no distilled files; work from the listed raw ranges. While a build
runs, a "Build in progress (started YYYY-MM-DD)" line sits under the status
line. -->

- `areas/{{area}}/` — unit {{#}} — pending

## Target layout

```
kb/
  INDEX.md                       # this file: status, map, one line per file
  areas/<area>/NN-<topic>.md     # one folder per unit's KB area (+ cross-source areas)
  exam/                          # only if the course has an exam
    overview.md                  # format, domains/weights, scoring, time strategy
    domain-<n>.md                # per-domain walkthrough → pointers into areas/
    comparisons.md               # "X vs Y" decision tables with "pick X when…" rules
```

A topic lives where the primary source teaches it; other areas
cross-reference it instead of duplicating it.

## Files

<!-- Rewritten by the verification pass: one line per file. -->
