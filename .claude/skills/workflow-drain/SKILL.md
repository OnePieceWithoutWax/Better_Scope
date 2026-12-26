---
name: workflow-drain
description: Drain the repo's workflow/ queue unattended - dispatch one subagent at a time to run workflow-retro, workflow-refine or workflow-work until no task older than the drain's start is left to move. Use only when asked to drain the queue, or to work all of it without stopping; for one task use workflow-work.
hooks:
  Stop:
    - hooks:
        - type: command
          command: 'uv run --quiet "${CLAUDE_PROJECT_DIR}/.claude/skills/workflow-drain/drain_guard.py" || exit 1'
          shell: bash
          timeout: 60
---

# workflow-drain

<!-- STUB. Purpose: run the other workflow skills back to back with nobody
answering. This session only dispatches; the folders and git hold all state.
drain_guard.py is the Stop hook that decides when the drain is over. It ends in
`|| exit 1` because uv exits 2 when it can't run a script, and a hook that exits
2 blocks the stop. -->

Run it in the main session, started in the repo root, never in a subagent. Every
drain is an unattended run (`workflow/CLAUDE.md`), even while the human watches.
Do no task work yourself.

## Steps

1. `git status --short`: uncommitted changes to tracked files mean stop and
   say so, naming the files. One exception: when every one is a modified task
   in `workflow/needs-review/`, they are the human's answers: `git add` them by
   name and commit them as they are. Then run
   `uv run "${CLAUDE_SKILL_DIR}/drain_guard.py" start`. It prints the drain's
   start timestamp, the cutoff: a task is eligible when its own is earlier.
2. List `1-start/`, `2-refined/`, `3-in-progress/`, `4-complete/` and
   `needs-review/` afresh and dispatch one general-purpose subagent, the first
   that applies:
   - a task in `4-complete/`: workflow-retro
   - an eligible task in `1-start/`, or an eligible one in `needs-review/` with
     at least one `**A:**` and none empty: workflow-refine
   - an eligible task in `3-in-progress/`, or one in `2-refined/` with no
     `Attended:` line in its header: workflow-work, for one task

   None applies: go to step 5.
3. Its prompt says: invoke that skill with the Skill tool and follow it; this
   is an unattended run; the cutoff is `<start>`; for workflow-work, do one
   task, then stop; start no subagents; report what moved where.
4. Never have two running. Wait for it in the same turn if the Agent tool lets
   you; otherwise end the turn, and its notification brings you back. Then:
   - `HEAD` moved: back to step 2.
   - It died partway: back to step 2 once. Uncommitted changes it left go to
     the next workflow-work subagent, named in its prompt.
   - `HEAD` did not move, or it found nothing to claim or a red GATE: step 5.
5. Finish by saying what moved where, what now waits in `needs-review/` and on
   what, which tasks in `2-refined/` wait for a session with the human, each with
   the text of its `Attended:` line, and which others are left and why. If the
   Stop hook answers that tasks are left, go back to step 2.

The human tells you to stop: run
`uv run "${CLAUDE_SKILL_DIR}/drain_guard.py" stop`, or the hook keeps you going.
