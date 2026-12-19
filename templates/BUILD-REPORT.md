# Build Report: {{COURSE_NAME}}

Built {{YYYY-MM-DD}} ({{full | thin | raw-only}} path).

## Sources

| Slug | Version / date | Pages | Roles |
|------|----------------|-------|-------|
| {{slug}} | {{version}} | {{N}} | {{roles}} |

## What was built

{{N}} files, ~{{lines}} lines across {{N}} areas{{, plus kb/exam/}}.
{{One line per area: files and focus.}}

## Verification performed

- Coverage: {{every unit area populated; exam files complete}}
- Orphan sweep: {{pages between ranges / topics in another area's range, and what was done}}
- "Absent" claims cross-checked by whole-corpus grep: {{claim → result}}
- Overlaps cross-referenced: {{area ↔ area}}
- Citation spot-checks: {{file → slug p. N → confirmed}}
- Source conflicts resolved: {{newer/primary kept; dropped claim noted in file}}

## Known source omissions

Topics absent from all sources (grep used). Flagged inline in the KB, never
filled from model knowledge.

- {{topic}} — `grep -ril "<term>" raw/` → no hits. {{Exam-critical? → official docs}}

## Deliberately skipped material

- {{slug pp. N–M}} — {{why (housekeeping, link dumps, out of scope)}}

## Image-only pages

- {{slug p. N}} — {{what was lost; read directly from the PDF? yes/no}}

## Build incidents

- {{interruptions, resumed agents, truncation fixes}}
