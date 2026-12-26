---
name: workflow-review
description: Go through every task in workflow/needs-review/ and workflow/pause/ with the human - list what each one waits on, check whether that still holds, and on the human's word move it back to 1-start, to pause, or to 4-complete as abandoned or forwarded. Use when asked to review, clear or go through needs-review or pause, to unblock or resume tasks, or to see what is waiting on the human.
---

# workflow-review

<!-- STUB. Purpose: the human-decided transitions out of needs-review and pause.
The human makes every decision; this skill carries it out, so answering a task
no longer ends in a hand-run git mv and commit. -->

Attended only: it runs when the human asks, in a session they are in - never
from workflow-work, a loop or an unattended run. It never refines, plans or
works a task; a resumed task goes to 1-start for refine.

## Steps

1. Read every task in `needs-review/` and `pause/`: QA first, then Context and
   the latest Log entries. For each, note what it waits on:
   - needs-review: each `**Q:**` whose `**A:**` is empty, and any `Blocked by:`
     task with the folder it now sits in.
   - pause: the latest `paused -` Log entry and its `**Resume when:**`. With no
     such entry, the reason in Notes or Context.
2. Check whether that still holds, from what the repo shows: answers filled in,
   blockers done (4-complete or 5-archive, not abandoned), the Resume-when
   condition met (a path exists, a task closed, a date passed). A condition the
   repo can't show is `unknown`, never a guess.
3. Print one table per pass, oldest first: timestamp, title, folder, waiting
   on, still holds (`yes` / `no` / `unknown`), proposed move.
   - **Pass 1, answered** - needs-review tasks with every `**A:**` filled and
     every blocker done. One whose Notes or answer says shelve or drop goes in
     pass 2.
   - **Pass 2, the rest** - the other needs-review tasks, then pause.

   The moves to propose:
   - **to 1-start** - all of pass 1; in pass 2, a Resume when that is met, or
     the last open question answered in step 4.
   - **stays** - an empty `**A:**` or an open blocker. Show the question.
   - **to pause** - from needs-review, only when Notes or an answer says shelve.
   - **to 4-complete** - Notes or an answer says drop it, or the reason it was
     kept is gone for good: Outcome `abandoned - <why>` or
     `forwarded - <where>`.
4. Take the human's decisions, one pass at a time:
   - Pass 1: ask once. One yes moves the whole list to 1-start (step 5); a task
     they hold back joins pass 2.
   - Pass 2: ask task by task. They may answer an open `**Q:**` in chat: write
     their words into its `**A:**` verbatim, nothing added or reworded, in place
     of a `[recommended]` answer if it holds one. When they accept that answer,
     delete only the flag. An answer you would have to paraphrase to fit, ask
     them to restate. A task with no decision stays.
5. Carry out each decided move with `git mv`:
   - to 1-start: nothing more; refine folds the answers in.
   - to pause: append `- <yyyy-mm-dd>: paused - <why>. **Resume when:**
     <condition>` to the Log, both in the human's terms.
   - to 4-complete: write the Outcome they gave.
6. One commit for the run, naming each move in the message. Then say which
   tasks still wait, and on what.
