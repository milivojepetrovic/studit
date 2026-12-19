# Build Plan: {{COURSE_NAME}}

How this course's sources become `kb/`. Page ranges were located by grep and
are **approximate**: every assignment verifies its range by reading the
first and last page before distilling (boundaries were off by 1–2 pages in
practice).

Build path: **{{full | thin | raw-only}}** ({{total}} pages; full fan-out
is for ≳ 300 pages).

## Sources

| Slug | Pages | Roles | Version |
|------|-------|-------|---------|
| {{slug}} | {{N}} | {{primary}} | {{version}} |

Likely image-only pages (from `raw/<slug>/EMPTY-PAGES.txt`): {{summary or "none"}}.

## Units → primary pages → KB area

| # | Unit | {{PRIMARY_SLUG}} pp. | KB area | Output files (planned) |
|---|------|----------------------|---------|------------------------|
| 1 | {{Unit}} | {{N–M}} | `kb/areas/{{area}}/` | {{01-topic.md, 02-topic.md}} |

## Clarifying-source map

Which clarifying pages merge into which area (or "grep `<topic>` within
pp. X–Y").

| Clarifying source | pp. | Content | → KB area(s) |
|-------------------|-----|---------|--------------|
| {{slug}} | {{N–M}} | {{cheat sheets / limits / comparisons}} | {{area}} |

## Cross-source areas

Topics with no unit of their own, assembled from several places.

| Area | Assembled from | Studied with unit |
|------|----------------|-------------------|
| {{area}} | {{slug pp. …; grep "<term>" in …}} | {{#}} |

## Exam map

<!-- Only when course.json has "exam". -->

| Output | From |
|--------|------|
| `kb/exam/overview.md` | {{slug pp. …}} |
| `kb/exam/domain-<n>.md` | {{slug pp. … per domain}} |
| `kb/exam/comparisons.md` | {{slug pp. …, plus comparison tables found in areas}} |

## Waves

1. Areas: {{list of assignments, ≤ ~4 concurrent per batch}}
2. Exam: overview; domain walkthroughs (one agent); comparisons
