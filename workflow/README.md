# workflow/

A per-repo task pipeline that you and Claude share, built from folders and
markdown files so it lives in git next to the code. The template is
`claude-templates/workflow/` in the instruction-library repo; a copy at
`<repo>/workflow/` is live. For a repo that should generate its own work toward a
goal, add the `goal-loop` template, kept beside this one in that library, on top.

## Why

It replaces the single `progress.md` handoff file, which only ever grew: current
state, history and decisions were mixed in one append-only stream with nothing
that retired an entry. Here each kind of information has a home with its own
lifespan:

- **Current state** - the task file, and which folder it sits in.
- **History** - `git log`, plus each task's Log section, which leaves the working
  set when the task completes.
- **Durable knowledge** - the repo's CLAUDE.md, which only you edit. A
  separate decisions folder had no writer, and a decision that can't say it was
  superseded reads as current forever.
- **Lessons not yet proven** - `lessons.md`, until they recur or age out.

A fresh session lists only the active folders - never the finished ones, which
grow forever - and loads the one task in progress. That is what keeps context
small. `fsm-diagram.md` shows how tasks move.

## Using it

- **Capture** - run `new-task.bat [title]`, or ask Claude to save something for
  later (workflow-capture). Either creates `1-start/<yyMMdd-HHmmss>-<slug>.md`
  from `task.template.md`. Rename the slug once the idea has a name; keep the
  timestamp, which is how other tasks refer to this one.
- **Refine** - workflow-refine turns captures into executable tasks in
  `2-refined/`, or parks them in `needs-review/` with a question. It first picks
  up every parked task you have answered.
- **Work** - workflow-work resumes the task in progress or claims the next one
  and works its plan steps in order, logging each, until Done when is verified
  or you stop it. A task small enough for one step can be captured, refined and
  worked in one sitting.
- **Retro** - workflow-retro reviews everything in `4-complete/`, writes a
  lesson task to `1-start/` when one is clearly worth acting on, notes a
  plausible one-off in `lessons.md`, and moves every task to `5-archive/`.
- **Review** - a task in `needs-review/` opens on its QA section: answer each
  empty `**A:**` in the file. That is enough: the next refine, in a drain too,
  picks the task up once none is empty, and an answer that says shelve or drop
  sends it to `pause/` or `4-complete/` instead. An A that starts with
  `[recommended]` holds the answer the agent suggests: delete the flag to accept
  it, or write your own over it. With the flag left in, it counts as empty, so
  nothing moves on a recommendation you haven't read. A long answer can go in
  `**Notes:**` with `see Notes` in the A, but an empty A keeps the task where it
  is. Notes work on a task in any state. Shelve anything into `pause/`, with
  a Log entry saying why and what would resume it. To drop a task for good,
  move it to `4-complete/`
  with Outcome `abandoned - <why>`, or `forwarded - <where>` for a global lesson
  you've passed on. Or ask for workflow-review: it lists everything in
  `needs-review/` and `pause/` with what each waits on and whether that still
  holds, takes your answers in chat, and makes the moves you confirm in one
  commit. The decision stays yours; it only saves the `git mv`.
- **Drain** - workflow-drain empties the queue with nobody answering: it
  dispatches one subagent at a time to run workflow-retro, workflow-refine or
  workflow-work until no task older than its own start can move. A question for
  you lands in `needs-review/`, and what you have answered there is picked up. A
  task that is settled but needs you present stays in `2-refined/` with an
  `Attended:` line, and the drain names it at the end.
  You don't have to commit your answers: when nothing else is changed, the drain
  commits them as it starts, so finish an answer before you start a drain. Ask
  for it in a session to watch, or run it headless from the repo root:

  ```bash
  claude -p "/workflow-drain" --permission-mode auto --permission-prompts none
  ```

  In Git Bash put `MSYS_NO_PATHCONV=1` in front, or it rewrites
  `/workflow-drain` into a Windows path. The skill needs `uv`, which runs its
  Stop hook. To end a watched drain early, tell it to stop.
- **Guard rails** - `GATE` in Settings is a command every code commit must
  pass, on Windows and Linux alike. A session gets three runs to fix what its
  own change broke, and a gate already red before any work stops the session
  without touching a task, so a broken baseline can't drain the queue into
  `needs-review/`. The Hard stop list names paths agents never edit, itself
  included, and the repo's root CLAUDE.md is on it by default: a bad
  instruction can't be tested and steers every later session, so no agent
  changes one unasked. Ask rules in `.claude/settings.json` make an edit there
  prompt you rather than rely on an agent remembering. They cover Claude's
  file tools and shell redirects, not a script that writes files itself, and
  the docs don't say whether they prompt in auto mode - so the contract keeps
  the rule as well. A gate that stays red, or a Hard stop edit you haven't
  approved in QA, sends the task to `needs-review/`.
- **Commits** - every claim, plan step and move is committed on its own. The
  checkpoints are what make the stuck rule mechanical - revert to the last
  commit and only the unfinished step is lost - and what let a session that
  dies mid-task (context exhausted, laptop closed) leave a clean tree for the
  next one. What differs is history. Locally, nothing is pushed mid-task and
  the checkpoints are squashed into one commit when the task completes, so
  `git log` shows one line per task; the Log section already holds the
  step-by-step story. In the cloud the container is thrown away when the
  session ends, so every checkpoint is pushed to the session's branch at once,
  and the squash happens when you squash-merge that branch - rewriting pushed
  commits would need a force-push. A task that stops in `needs-review/`, or goes
  back to `2-refined/` to wait for you, keeps its checkpoints either way: they
  mark where the next session picks up.
- **Unattended** - local only, through workflow-drain. Every drain counts as
  unattended, watched or not, so its subagents never wait on you: they park a
  question, and they never edit a Hard stop path even when your answer in QA
  allows it. A task with such an edit, or another step only you can do, gets the
  steps before it done. Then, if you have already said yes, it goes back to
  `2-refined/` with an `Attended:` line that says what it needs you for: drains
  pass it by, and workflow-work in a session you are in claims it as usual.
  Asking again in `needs-review/` left you a question with nothing to decide, and
  answering it sent the task round once more. To list these tasks:
  `grep -H '^Attended:' workflow/2-refined/*.md`. Running a deploy script is
  not such an edit: the source is the truth and a deploy only copies it, so a
  drain can finish a task that changes a deployed skill. The cutoff at the
  drain's start is what ends it: a retro files lesson tasks and work files
  follow-ups, so without one a run could feed itself forever. A Stop hook in the
  skill's frontmatter, `drain_guard.py`, checks that rather than trusting the
  model. It stops blocking once nothing eligible is left or a round makes no
  commit, and it never runs in a session that didn't invoke the skill. One task
  is in progress at a time.
- **Cloud** - parked. A cloud Routine can't do what the first design assumed:
  `gh pr` is blocked, branch deletion is rejected, and every run acts as you, so
  pushed claims, `task/` branches and self-merge strand tasks. The contract's
  unattended rules don't cover it until one real Routine run on a scratch repo
  has opened, rejected and merged a PR. `routine-prompt.template.md` stays as a
  starting point and isn't deployed.

## Lessons

The retro has three outcomes, not two. Archive-or-task either drops one-off
lessons or turns each into a task, and the second is the churn the old
improvement loop produced. The watch list works like a debounce: one
observation is noise, so `lessons.md` holds it until a second task shows the
same lesson, then both become one task. Lines go after 60 days; without decay,
the list becomes `progress.md` again. Clear calls skip the list both ways -
noise is archived, an obvious fix or a lesson that caused a wrong result
becomes a task at once - and so do lessons whose fix belongs outside the repo.
Those go straight to the other repo's `1-start/`, unpushed, where its own refine
and Hard stop list decide what happens to them. They come to you only when
that repo has no `workflow/` or its checkout can't be pinned down: with no queue
and no Hard stop list there, nothing else would stop a wrong edit. The bar is
two matches, fixed rather than a setting: in a solo repo three matching tasks
inside 60 days rarely happen, and a higher bar turns the list into a slow
delete.

The Lesson line is written by the session that did the work, the worst judge
of it. So the retro also reads what the task file shows on its own - repeated
questions, GATE reruns, a rewritten plan - and considers a lesson for a task
that shows them even when it says `Lesson: none`.

## Files

| Path | Purpose | Deployed as |
| --- | --- | --- |
| `claude-md.template.md` | The agent contract: settings, states, transitions, Ready/Done, rules | `workflow/CLAUDE.md` |
| `README.md` | This file: why, how, what each file is | `workflow/README.md` |
| `fsm-diagram.md` | Mermaid view of the transition table | as is |
| `settings.template.json` | `Edit` ask rules for the default Hard stop paths | merged into `.claude/settings.json` |
| `task.template.md` | Blank task, copied by the script and by workflow-capture | as is |
| `task-example.md` | Annotated task: what each section is for, QA included | as is |
| `new-task.ps1` / `.bat` | Human capture into `1-start/` | as is |
| `skills/workflow-capture/` | Agent capture into `1-start/`; works where PowerShell doesn't | `.claude/skills/` |
| `skills/workflow-refine/` | `1-start` to `2-refined` or `needs-review`; answered `needs-review` tasks back in | `.claude/skills/` |
| `skills/workflow-work/` | Claim, work the plan, complete or park | `.claude/skills/` |
| `skills/workflow-retro/` | `4-complete` to `5-archive`, writing lesson tasks | `.claude/skills/` |
| `skills/workflow-review/` | `needs-review` and `pause` out, on the human's word | `.claude/skills/` |
| `skills/workflow-drain/` | Runs the retro, refine and work skills in subagents until the queue is empty; `drain_guard.py` is its Stop hook | `.claude/skills/` |
| `routine-prompt.template.md` | Prompt for an unattended cloud Routine - parked | not deployed |
| `1-start/` to `5-archive/`, `needs-review/`, `pause/` | State folders, `.gitkeep` only | as is |
| `lessons.md` | The retro's watch list of one-off lessons; empty in the template | as is |
| `CLAUDE.md` | Rules for editing this template | not deployed |
| `deploy_workflow.py` | Deploys this template into a repo, or updates a deployed copy | not deployed |

## Deploy to a repo

From the root of the instruction-library repo:

```bash
uv run claude-templates/workflow/deploy_workflow.py <target-repo> --gate "<command>" --dry-run
```

Read the list and the diffs it prints, then run it again without `--dry-run`.
`--gate none` is for a repo with no gate yet, or one whose tests don't pass
today: a red gate stops every session. Add `--hard-stop <path>` for each further
path agents must never edit, such as another instruction file. When Claude runs
it, GATE and the extra paths are yours to confirm: it may suggest them, never
fill them in.

The script:

1. Refuses, writing nothing, if the target already has a `workflow/` folder or a
   `.claude/skills/workflow-*` skill, if a `--hard-stop` path matches nothing
   there, or if the template holds a file the script doesn't know. A new
   template file needs a row above and an entry in the script.
2. Copies the "as is" rows and this README to `<repo>/workflow/`.
3. Writes `claude-md.template.md` to `workflow/CLAUDE.md` without its template
   comment, with `GATE` and the extra Hard stop paths filled in.
4. Merges `settings.template.json` into `<repo>/.claude/settings.json`, plus an
   `Edit(/<path>)` ask rule per extra Hard stop path. No existing key or rule is
   dropped; the file is re-indented to two spaces.
5. Copies `skills/*` to `<repo>/.claude/skills/`. Project scope matters: a cloud
   session clones the repo, so user-scope skills on your machine aren't there.
   In the instruction-library repo itself, `claude-setup/deploy-manifest.toml`
   installs them from here instead of copies.
6. Adds one line to the repo's root CLAUDE.md, creating the file if absent:
   "Tasks live in `workflow/` - read `workflow/CLAUDE.md` before starting work."
7. Lists every file created or changed and shows the diffs of the two merged
   ones. It never commits: review the result, say beside each extra Hard stop
   path why it is there, and commit.

The `goal-loop` template goes on top afterwards, by the steps in its own README.

### Update a deployed copy

```bash
uv run claude-templates/workflow/deploy_workflow.py <target-repo> --update --dry-run
```

Again without `--dry-run` writes it. An update brings the contract, this README,
the other "as is" files and the skills up to the template, and adds ask rules
that are missing. It keeps `GATE`, the extra Hard stop entries with their notes,
`lessons.md`, every task and the root CLAUDE.md. It never deletes: a file the
template has dropped stays.

It refuses, writing nothing, if a file it would replace was edited in the target,
which it can tell because the file matches no committed version of the template.
So commit the template before you deploy from it. Move such an edit into the
template or revert it there. It also refuses on a Hard stop entry that isn't
``- `<path>` - why``, because that path would get no ask rule.
