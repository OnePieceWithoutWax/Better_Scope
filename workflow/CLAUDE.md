# workflow/ - rules

Task tracking for this repo. One markdown file per task, named
`<yyMMdd-HHmmss>-<slug>.md`: the timestamp in UTC, the slug lowercase `a-z0-9`
and hyphens. **The folder a task sits in is its state.** No status field, no
index file - the moment status lives in two places it lives in neither.

## Settings

```
GATE: uv run pytest   must exit 0 before any commit that changes code, on Windows and Linux alike; `none` if the repo has no gate yet
```

## Hard stop

Paths agents never edit (see Rules). Only a human changes this list. Each one
has an `Edit` ask rule in `.claude/settings.json`, so an edit prompts the human.

- `CLAUDE.md` - the repo's instructions
- `workflow/CLAUDE.md` - this file, the list included
- `.claude/` - skills and settings
<!-- Add the repo's own entries at deploy, one per line: `<path>` - why, or what
would lift it. Every other instruction file the repo has goes here, and so does
work not yet designed or that a human wants to own. Add an ask rule for each. -->

## States

| Folder | Holds | Moved out by |
| --- | --- | --- |
| `1-start/` | Raw captures. Never executed. | agent (refine) |
| `2-refined/` | Tasks that meet the Definition of Ready. | agent (claim) |
| `3-in-progress/` | The claimed task - at most one. | agent (work) |
| `4-complete/` | Done, abandoned or forwarded; not yet reviewed. | agent (retro) |
| `5-archive/` | Retro done. Terminal. | - |
| `needs-review/` | Waiting on a human; the question is in QA. | human (or workflow-review); agent (refine) once answered |
| `pause/` | Shelved by a human; why is in the Log. | human (or workflow-review) |
| `lessons.md` | Not a state: the retro's watch list of lessons seen once. | - |

## Transitions

| From | To | Who | When |
| --- | --- | --- | --- |
| 1-start | 2-refined | agent | Definition of Ready met |
| 1-start | needs-review | agent | a question only a human can answer |
| 2-refined | 3-in-progress | agent | claim (see Rules) |
| 3-in-progress | 3-in-progress | agent | one plan step done, more remain |
| 3-in-progress | 2-refined | agent | unattended run, next step needs the human present (`Attended:`) |
| 3-in-progress | 4-complete | agent | Definition of Done met |
| any | needs-review | agent or human | blocked, failing, failed GATE, an empty `**A:**`, or needs a decision |
| any, needs-review | pause | human | shelved or declined |
| needs-review | 1-start | agent (refine) or human | every `**A:**` filled in |
| pause | 1-start | human | resumed |
| needs-review, pause | 4-complete | human | abandoned (Outcome `abandoned - <why>`) or forwarded (Outcome `forwarded - <where>`) |
| 1-start | 4-complete | agent | forwarded to another repo's queue (see Rules) |
| 4-complete | 5-archive | agent | retro has reviewed the Outcome |

**any** means 1-start, 2-refined or 3-in-progress. **human** means the
human decides: they make the move by hand, or an agent makes it on their word:
workflow-review in that session, workflow-refine on a written `**A:**`.

## Definitions

- **Ready:** Goal, Context pointers, a Plan in steps of about one session each,
  at least one checkable Done-when item, and no empty `**A:**` in QA.
- **Done:** every Done-when box ticked with its evidence (command and result) in
  the Log, the Lesson line written as the Outcome (see Lessons), and no
  hand-off or unverified item remains only in the Log: each has its own task.
  An abandoned or forwarded task skips the Done-when check; its Outcome says
  why.

## Header lines

Under the H1, before QA. Tasks refer to each other by timestamp - the
`yyMMdd-HHmmss` that starts the file name - never by path or slug: the folder
changes, and the slug can be renamed.

- `Priority: normal | high` - always present. High jumps the pull queue.
- `Blocked by: <timestamp>, ...` - not claimable until every listed task is
  done: in 4-complete or 5-archive, and not abandoned.
- `Attended: <step and why>` - the next plan step needs the human present (a
  Hard stop edit approved in QA, a paste into a settings field) and nothing is
  left to decide. Unattended runs leave the task in 2-refined; any other session
  claims it as usual and deletes the line once that step is done.

## QA fields

Every task opens with a `## QA` section: the place for anything that needs, or
comes from, a human.

- `**Q:**` - a question from an agent, added above `**Notes:**` and immediately
  followed by its `**A:**` line. Several questions get one pair each, never a
  list under one `**A:**`. A blank line separates each pair from the next one
  and from `**Notes:**`.
- `**A:**` - the human's answer. An agent with an answer to recommend writes it
  here along with the question, as `[recommended] <answer>`; with none, it leaves
  the line empty. Deleting the flag accepts the answer; any text without the flag
  is the human's own. Empty means unanswered, here and in every skill: nothing
  before the next field or heading, or an answer that still starts with
  `[recommended]`. An answer too long for the line goes in `**Notes:**`, with
  `see Notes` in A.
- `**Notes:**` - free feedback from the human at any time. Read it before
  refining or working the task; it overrides the rest of the file.
- Agents never add or edit text inside `**A:**` or `**Notes:**`. Two
  exceptions: a `[recommended]` answer in an `**A:**` that holds nothing else,
  and workflow-review, which writes into `**A:**` an answer the human gives in
  that session, verbatim, or deletes the flag when they accept.
- Answered pairs stay as the record; refine folds each answer into Goal, Plan
  or Done when.

## Rules

- Start of session: `ls workflow/1-start workflow/2-refined
  workflow/3-in-progress workflow/needs-review`. Resume the task in
  3-in-progress if there is one; otherwise claim.
- Never execute from 1-start. Never load 4-complete/, 5-archive/ or
  lessons.md by default; grep them when history matters.
- Pull order: oldest timestamp first; `Priority: high` goes first; skip any task
  still blocked and, in an unattended run, any with an `Attended:` line. A
  task whose blocker was abandoned or sits in pause goes to needs-review with a
  `**Q:**` naming the blocker: drop the step, replan, or abandon?
- Claim = `git mv` to 3-in-progress and commit, before any work. One task in
  3-in-progress at a time.
- Work plan steps in order until Done, or until the human stops you. After
  each step append a Log entry (date, what was done, evidence) ending in
  `**Next:**`; a resumed task picks up from the latest one.
- A task small enough for one step may be captured, refined and worked in one
  session - still logged, still with a Lesson line.
- Before claiming or resuming, run GATE on the clean tree. If it fails, stop
  and say so, touching no task: on a red baseline every task would fail.
- Run GATE before every commit that changes code; commits that only touch task
  files skip it. If your change fails it, fix and rerun - up to three runs per
  step. A third failure, or one your change didn't cause, means the task is
  stuck.
- Stuck - blocked, GATE still red, a Hard stop edit not approved in QA, or the
  plan is wrong: revert the unfinished step's uncommitted changes and move the
  task to needs-review. Steps already committed stay; the working tree is clean
  after every move.
- Agents never edit a Hard stop path on their own initiative - only when the
  human in the session asks for that edit or QA approves it, and never in an
  unattended run. A task that needs one goes to needs-review with a `**Q:**`
  naming the path; once approved, it gets an `Attended:` line instead.
- Deploying is not editing. When a Hard stop path is generated from a source in
  this repo, any run, unattended too, may run the deploy script for it, target
  by target, once the diff it would make holds only this task's committed source
  change.
- Before moving a task to needs-review, add what you need as a `**Q:**` in QA;
  evidence goes in the Log. Never guess past a question.
- A task in any state (see Transitions) with an empty `**A:**` goes back to
  needs-review. One in pause stays there.
- Agents never move tasks into or out of pause, or out of needs-review,
  except to carry out the human's decision: workflow-review in an attended
  session, or workflow-refine, unattended runs included, for a needs-review
  task whose every `**A:**` is filled in.
- A move into pause appends a Log entry:
  `- <yyyy-mm-dd>: paused - <why>. **Resume when:** <condition>`.
- Refine is idempotent: a returning task that still holds passes straight
  through.
- Refine splits a task whose plan runs past 5 steps. Each part becomes a new
  task in 1-start; the parent stays in 2-refined, `Blocked by:` its children,
  keeping only the integration work and its own Done when.
- Work found mid-task that is outside its scope becomes a new file in 1-start
  (workflow-capture), not scope creep.
- Work that belongs in another repo goes to that repo's queue without asking,
  when its checkout is on this machine and has `workflow/1-start/`. Create the
  task there from that repo's `task.template.md`, named with the current UTC
  time, with only the H1, Goal and Context filled in and this repo and task named
  in Context. Commit that one file there by path; don't push, and touch nothing
  else there. No `workflow/` there, no checkout, or more than one: the task goes
  to needs-review here, with a `**Q:**` asking where it goes. A capture here that
  is forwarded moves to 4-complete with Outcome `forwarded - <repo> <timestamp>`.

## Unattended runs

A run is unattended when its prompt says so or `WORKFLOW_UNATTENDED=1` is in
the environment. Every workflow-drain run is one, watched or not. Local
sessions only: nothing here is designed for a cloud Routine yet.

- Never ask. A question goes to needs-review with the task, as a `**Q:**`.
- Never edit a Hard stop path, even when the task's QA grants it; a deploy from
  source is not an edit (see Rules).
- A step that needs the human present: do the steps before it, then stop. If
  nothing is left to decide, add the `Attended:` line and move the task back to
  2-refined. If something is, such as a Hard stop edit QA doesn't approve, move
  it to needs-review with a `**Q:**` naming the step and any such path.
- A task found in 3-in-progress with an `Attended:` line goes back to 2-refined,
  with nothing done on it.
- Given a cutoff timestamp, leave every task not older than it where it is,
  whatever its folder; it still blocks a task that names it. New tasks are
  filed as usual and wait for the next run.

## Commits

Every claim, plan step and move is its own commit: a checkpoint, so a stuck
step reverts to the last one and a later session resumes from it. The task
file goes in the same commit as the code it describes. Subjects start with the
task's timestamp: `<timestamp> claim | step <n> | complete | needs-review:
<what> | attended: <what>`. A retro, review or loop run makes one commit for the
whole run.

What happens to the checkpoints depends on where the session runs.
`CLAUDE_CODE_REMOTE=true` in the environment means cloud; anything else is
local.

- **Local** - commit, don't push mid-task. After the move to 4-complete is
  committed, squash the task into one commit: find the claim with
  `git log -1 --diff-filter=A --format=%H -- workflow/3-in-progress/<file>`,
  `git reset --soft <claim>^`, and commit with subject
  `<timestamp> <slug>: <what it delivered>`. Squash only when every commit
  since the claim names this task's timestamp and none is pushed
  (`git branch -r --contains <claim>` prints nothing); otherwise leave the
  checkpoints as they are. A task moved to needs-review or back to 2-refined
  keeps its checkpoints.
- **Cloud** - the container is discarded when the session ends, so push after
  every commit, to the session's branch, never the default branch. Never
  squash or rewrite a pushed commit: the human squash-merges the branch.

## Lessons

A completed task's Outcome is its Lesson line:
`Lesson: <what an agent should do differently> (<the file or skill it concerns>)`,
or `Lesson: none`. One sentence; the story stays in the Log. An abandoned or
forwarded task's Outcome is `abandoned - <why>` or `forwarded - <where>`
instead.

workflow-retro reviews every task in 4-complete; its skill holds the
procedure. It never edits instructions: every fix is a task, refined, planned
and verified like any other change. A fix that belongs outside this repo is
forwarded as Rules says.

## Skills

`workflow-capture`, `workflow-refine`, `workflow-work`, `workflow-retro`,
`workflow-review`, `workflow-drain` - in `.claude/skills/`.
