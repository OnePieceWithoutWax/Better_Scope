---
name: workflow-capture
description: Save an idea, suggestion or prompt as a new task in workflow/1-start/ without acting on it. Use when the user says "save that for later", "queue this", "add a task", or when work in progress turns up a follow-up that is outside the current task's scope.
---

# workflow-capture

<!-- STUB. Purpose: the agent-side twin of new-task.ps1 - same output, but it
works in cloud runs where PowerShell may not exist. Absorbs
prompts-que/save-that-prompt-for-later-skill.txt. -->

Creates exactly one file in `workflow/1-start/`. Never refines, plans or executes.

## Steps

1. Scan the titles in `1-start/`, `2-refined/`, `3-in-progress/` and
   `needs-review/`. If an open task already covers the idea, say which and
   stop. If one covers only part of it, carry on and name it in Context as
   `Related: <timestamp>`; refine decides whether to merge them.
2. Copy `workflow/task.template.md` to
   `workflow/1-start/<yyMMdd-HHmmss>-<slug>.md`, named as `workflow/CLAUDE.md`
   says: the UTC time (`date -u +%y%m%d-%H%M%S`) and a slug of lowercase
   `a-z0-9` and hyphens.
3. Fill the H1. Put the idea in Goal close to verbatim and what prompted it in
   Context. Leave the rest empty - refinement is a separate step.
4. Commit it with the change that spawned it, or alone.
