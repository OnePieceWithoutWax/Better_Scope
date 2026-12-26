---
name: workflow-work
description: Work the repo's workflow/ queue - resume the task in 3-in-progress or claim the next from 2-refined, work its plan steps in order with a Log entry for each, and move it to 4-complete once Done when is verified, or to needs-review when stuck. Use when asked to work the queue, do the next task, or continue a workflow task.
---

# workflow-work

<!-- STUB. Purpose: the 2-refined -> 3-in-progress -> 4-complete | needs-review
transitions. Each step is logged and committed on its own, so a later session
can pick up from the latest **Next:**; locally the checkpoints are squashed once
the task completes. -->

## Steps

1. Run the start-of-session listing under Rules in `workflow/CLAUDE.md`, then
   GATE on the clean tree; red means stop and report, touching no task. If
   3-in-progress has a task, resume from its latest `**Next:**`. Otherwise
   claim one per `workflow/CLAUDE.md` (pull order, claim rule) - a task
   blocked by an abandoned or paused one goes to needs-review as the pull
   order says. Read QA Notes before starting; they override the plan. In an
   unattended run, or given a cutoff timestamp, follow Unattended runs in
   `workflow/CLAUDE.md`: an unattended run never claims a task with an
   `Attended:` line, and moves one found in 3-in-progress back to 2-refined,
   commits, and goes to step 7. Nothing to claim: say so and stop.
   On a new claim, after the `git mv` and before its commit, run each
   Done-when command that can run now without side effects and log the results,
   ending in `**Next:**`. If one differs from the result noted in the task, or
   passes with no reason noted, recheck Context and Plan before step 2; if the
   plan no longer holds, go to step 6.
2. Do the next plan step. In an unattended run, don't start one that needs the
   human present. Nothing left to decide about it: add the `Attended:` line
   (Header lines in `workflow/CLAUDE.md`) and a Log entry ending in `**Next:**`,
   `git mv` to 2-refined, commit, and go to step 7. Otherwise go to step 6.
3. Run the Done-when checks the step affects, then GATE (Settings in
   `workflow/CLAUDE.md`); keep each command and result. GATE failing on your
   change: fix and rerun, up to three runs. Still red, or red for a reason the
   step didn't cause: go to step 6.
4. Append a Log entry - date, what was done, evidence, `**Next:**` - with the
   Edit tool, in a call of its own. Delete an `Attended:` line that names the step
   just done. Then commit it with the code (Commits in
   `workflow/CLAUDE.md`: subject, and push only in the cloud) in one Bash command
   that commits only if the entry is staged:
   `git add <files> <task file> && git diff --cached -- <task file> | grep -q '^+.*\*\*Next:\*\*' && git commit ...`.
   Nothing committed: check the entry first, then rerun. Steps remain: back to
   step 2, unless the human stops you.
5. Every Done-when item verified: read the whole Log for each hand-off or
   unverified item (Done in `workflow/CLAUDE.md`) - a person's name with a
   to-do, "not run", "not done" (by scope too), "unverified", "follow-up", or
   the same in other words. Skip what a later entry settled and what already
   has its own task. File each of the rest: workflow-capture for what an agent
   can do; for what only the human can do, the same new file but in
   needs-review, with a `**Q:**` asking for it. Note each new timestamp in the
   Log. Then write the Lesson line as the Outcome (Lessons in
   `workflow/CLAUDE.md`), `git mv` to 4-complete and commit, the new task files
   in that same commit. Local session: squash the task's checkpoints into one
   commit as Commits says, or say why you left them.
6. Stuck (Rules in `workflow/CLAUDE.md`): revert the unfinished step, write the
   evidence in the Log and what you need as a `**Q:**` in QA, `git mv` to
   needs-review and commit.
7. Finish by saying where the task ended up. Told to do one task, as a drain
   does: stop here, whichever folder it is in, and claim no other.
