---
name: workflow-retro
description: Review every task in workflow/4-complete/ - its Lesson line and the signals in its QA and Log - turn lessons worth acting on into new tasks in 1-start/, note one-off lessons in workflow/lessons.md until they recur, and move each reviewed task to 5-archive/. Use when asked to run a retro or review completed tasks, or when 4-complete/ is not empty at the start of a work session.
---

# workflow-retro

<!-- STUB. Purpose: the 4-complete -> 5-archive transition, and the workflow's
self-improvement step. Output is tasks, never edits, so every improvement goes
through refine, plan and verify like any other change. -->

Runs as its own pass with fresh context, over all of `4-complete/` at once: the
session that did the work is the worst judge of it, and patterns only show
across tasks. So the Lesson line is where it starts, not all it reads.

## Steps

1. For every task in `4-complete/`, read the Outcome (Lesson line, abandoned or
   forwarded reason), QA and Log. Look for signals the session may not have
   reported: more than one `**Q:**` (each needs-review trip adds one), a GATE
   failure or rerun in the Log, a Plan rewritten after the claim. A task with
   any of them gets a lesson considered even when it says `Lesson: none`.
2. Read the titles of open tasks and `workflow/lessons.md`, so nothing is filed
   twice.
3. Decide each lesson one of three ways:
   - **Archive, no action** - noise, or nothing an agent would do differently.
     The default.
   - **Lesson task** - a clear yes: it would have changed what an agent did and
     will recur, or it caused a wrong result.
   - **Watch** - plausible, but seen once.
4. Lesson task: workflow-capture into 1-start with the source tasks'
   timestamps in Context and the most deterministic fix as the Goal - a test or hook over a
   skill change, a skill change over a CLAUDE.md line. A fix that belongs
   outside this repo (the global instructions, another repo) is forwarded
   instead, as Rules in `workflow/CLAUDE.md` says; it is never watched. Find the
   checkout by a path in the source task, else a repo of that name beside this
   one or in a sibling of this repo's parent folder.
5. Watch: append `- <yyyy-mm-dd> <task-timestamp> (<file or skill>): <lesson>` to
   `lessons.md`. If a line from a different task already holds the same lesson
   (match on what an agent should do differently, not on wording), write the
   lesson task as in step 4, citing both, and delete both lines.
6. Delete each line in `lessons.md` older than 60 days.
7. `git mv` each reviewed task to 5-archive. One commit for the run.
