---
name: add-course
description: Use when the user wants to start a new course, subject, or study workspace (typed as /add-course <slug>), before any source documents have been added for it.
---

# Add Course

Create an empty course workspace and select it for this conversation. This
skill does not copy, inspect, or process documents, and it writes no
configuration, curriculum, KB, or state. `/init-course` does all of that.

## Steps

1. **Validate the slug.** Exactly one argument, lowercase letters, digits,
   and hyphens, starting with a letter or digit (e.g. `organic-chemistry`,
   `linear-algebra`). Not a path. If it is missing or invalid, propose a
   valid slug derived from what the user said and ask them to confirm it.
2. **Check for a collision.** If `.courses/<slug>/` already exists, say so,
   change nothing, and suggest `/use <slug>` to open it or another slug.
3. **Create** `.courses/<slug>/docs/` (with `mkdir -p`) and nothing else.
4. **Select** the new course for this conversation, replacing any earlier
   selection.
5. **Tell the user**, briefly:
   - the course `<slug>` is created and selected;
   - place the source documents (PDFs) in `.courses/<slug>/docs/`;
   - then run `/init-course`;
   - the workspace is private data that Git ignores here, so it needs its own
     private backup once it holds a KB and study state.
