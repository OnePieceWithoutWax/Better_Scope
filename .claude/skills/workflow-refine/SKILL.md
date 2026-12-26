---
name: workflow-refine
description: Turn raw captures in workflow/1-start/ into executable tasks (goal, context, plan, checkable Done when) and move each to 2-refined, or to needs-review with a question. First takes the tasks in workflow/needs-review/ whose questions are all answered back into 1-start. Use when asked to refine, groom or plan tasks, or when 1-start/ is not empty, or needs-review/ holds an answered task, at the start of a work session.
---

# workflow-refine

<!-- STUB. Purpose: the 1-start -> 2-refined | needs-review transition, 1-start ->
4-complete for a capture forwarded to another repo, and
needs-review -> 1-start for a task the human has answered in the file.
Refining and planning are one step: a task in 2-refined can be executed with no
further thinking about what to do. -->

## Pick up answered tasks

Before the steps below, take every task in `needs-review/` that has at least one
`**A:**` and none empty (QA fields in `workflow/CLAUDE.md`); given a cutoff, only
those older than it. Read the answers and Notes, and `git mv` each by what they
say:

- **Shelve it:** to pause, with the Log entry a move there needs, in the human's
  words. No condition given: `**Resume when:** the human says so`.
- **Drop it**, or no to doing the task at all: to 4-complete, with Outcome
  `abandoned - <why>`, or `forwarded - <where>` if they say they passed it on.
- **Nothing decided**, or answers that contradict each other: it stays, with a
  new `**Q:**` saying what is still open. Never leave one here without a new
  question: a drain would count it as answered and end early.
- **Anything else:** to 1-start.

`git add` each file after its move, so an answer not committed yet goes in too.
One commit for all of them, naming each task and where it went. None: no commit.

## Steps (per file in `1-start/`, oldest first)

Take at most 8 captures per run. A capture linked to one of them by `Related:`,
in either direction, comes along even past the cap: step 4 may merge the two.

1. Read the task's QA first (answers and Notes), then the rest of the task and
   every file its Context points at.
2. An empty `**A:**` means it came back unanswered: `git mv` to needs-review.
   Otherwise, if the work belongs in another repo and no answer says to do it
   from here, forward it as Rules in `workflow/CLAUDE.md` says, and go on to
   the next capture. Find the checkout by a path in the task, else a repo of
   that name beside this one or in a sibling of this repo's parent folder.
3. Returning from needs-review or pause and still holds once the answers are
   folded in? Add the `Attended:` line if step 9 calls for one, then move it
   straight to 2-refined (idempotent).
4. Context names a `Related:` task? If it is the same work and still in
   1-start or 2-refined, fold this capture's Goal and Context into it and
   `git rm` the capture in the same commit. Re-check the merged task against
   the Definition of Ready; if it no longer holds, add a `**Q:**` and move it
   to needs-review. Otherwise refine this one on its own, with `Blocked by:`
   the related task if order matters.
5. Recompute every number the task states or you restate (files, items, rows)
   from the thing it counts before writing it into Goal, Plan or Done when;
   never add to a stated total.
6. Task removes, renames or re-shapes something other files reach (function,
   parameter, return value, setting, path)? Grep the whole repo for
   every way it is reached: code, tests, notebooks, config, docs. Read the hits
   and fix a pattern that matches unrelated text or misses a known use. List the
   command and its hits in Context, make what must change together one Plan step
   (never one per package or folder), and put the same grep in Done when with the
   hits it should leave.
7. Fill Goal, Context (pointers, not pasted content), Plan (numbered, about one
   session per step), Done when (commands where possible), Out of scope -
   folding in every QA answer and Note.
   Run every Done-when command as you write it and note today's result beside
   it ("0 today"). One that can't run yet or has side effects: note that
   instead. One that can never pass (a missing tool, a grep that hits the task
   file): fix it. One that passes already: fix it, or note what it guards.
8. Plan longer than 5 steps? Split per `workflow/CLAUDE.md`: children in 1-start via workflow-capture, the
   parent kept in 2-refined with `Blocked by:` its children.
9. Anything that needs a human decision: add a `**Q:**` with its `**A:**` in QA,
   flagged `[recommended]` when you have an answer to recommend (QA fields in
   `workflow/CLAUDE.md`), and `git mv` to needs-review.
   A step that needs the human present but no decision (a Hard stop edit QA
   approves, a paste into a settings field) is not a question: say so in that Plan
   step, and if it is the next step to do, add an `Attended:` line (Header lines
   in `workflow/CLAUDE.md`).
10. Otherwise check the Definition of Ready in `workflow/CLAUDE.md` and `git mv`
   to 2-refined.
11. One commit per task moved.

End the run by naming the captures left in `1-start/`; a second run takes them
with fresh context.
