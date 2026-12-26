# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Stop hook for workflow-drain: no stopping while eligible tasks are left.

SKILL.md declares it, so it runs only in a session that invoked the skill.
Eligible means a file name timestamp earlier than the drain's own start.

    drain_guard.py start   write the marker, print the start timestamp
    drain_guard.py stop    delete the marker, so the session may stop
    drain_guard.py         the hook: Stop input on stdin, a block on stdout
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# Deployed at <repo>/.claude/skills/workflow-drain/.
REPO = Path(__file__).resolve().parents[3]
TASK_NAME = re.compile(r"(\d{6}-\d{6})-.+\.md")
BLOCKED_BY = re.compile(r"^Blocked by:(.*)$", re.MULTILINE)
# The next step needs the human present, so no drain can work the task.
ATTENDED = re.compile(r"^Attended:", re.MULTILINE)
OPEN_FOLDERS = ("1-start", "2-refined", "3-in-progress", "needs-review")
QA_SECTION = re.compile(r"^## QA\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
# Quoted text may hold headings and fields; the opening fence alone still counts
# as an answer.
CODE_BLOCK = re.compile(r"^```.*?^```", re.MULTILINE | re.DOTALL)
ANSWER = re.compile(
    r"^\*\*A:\*\*(.*?)(?=^\*\*(?:Q|A|Notes):\*\*|^#+ |\Z)", re.MULTILINE | re.DOTALL
)
# An agent's suggestion, not an answer until the human deletes the flag.
RECOMMENDED = "[recommended]"


def git(*args: str) -> str:
    """Return the output of a git command run in the repo."""
    result = subprocess.run(
        ["git", "-C", str(REPO), *args], check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def marker_path() -> Path:
    """Return the marker's path: it exists only while a drain is running."""
    return REPO / git("rev-parse", "--git-path", "workflow-drain")


def tasks(folder: str) -> dict[str, Path]:
    """Return the tasks in a workflow/ folder, keyed by timestamp."""
    found = {}
    for path in (REPO / "workflow" / folder).iterdir():
        if match := TASK_NAME.fullmatch(path.name):
            found[match[1]] = path
    return found


def answered(text: str) -> bool:
    """Tell whether a task has at least one `**A:**` in QA and none empty.

    An answer that still starts with the `[recommended]` flag counts as empty.
    """
    section = QA_SECTION.search(CODE_BLOCK.sub("```", text))
    answers = [a.strip() for a in ANSWER.findall(section[1])] if section else []
    return bool(answers) and all(
        answer and not answer.startswith(RECOMMENDED) for answer in answers
    )


def eligible(start: str) -> list[str]:
    """List the tasks a drain started at `start` can still move, retro first.

    A task in 2-refined waits while a task it is blocked by is open. A blocker
    in pause does not hold it: workflow-work sends such a task to needs-review.
    One with an `Attended:` line waits for the human; in 3-in-progress it counts,
    because workflow-work moves it back to 2-refined.
    A task in needs-review counts once answered: workflow-refine picks it up.
    """
    open_tasks = {stamp for folder in OPEN_FOLDERS for stamp in tasks(folder)}
    left = [f"4-complete/{path.name}" for path in tasks("4-complete").values()]
    for folder in ("needs-review", "1-start", "3-in-progress", "2-refined"):
        for stamp, path in sorted(tasks(folder).items()):
            if stamp >= start:
                continue
            text = path.read_text(encoding="utf-8")
            if folder == "needs-review" and not answered(text):
                continue
            header = text.split("\n## ", 1)[0]
            if folder == "2-refined" and ATTENDED.search(header):
                continue
            blockers = re.findall(r"\d{6}-\d{6}", " ".join(BLOCKED_BY.findall(header)))
            if folder == "2-refined" and open_tasks.intersection(blockers):
                continue
            left.append(f"{folder}/{path.name}")
    return left


def guard(hook_input: dict[str, Any]) -> dict[str, str] | None:
    """Decide whether the session may stop.

    Args:
        hook_input: The JSON Claude Code passes to a Stop hook.

    Returns:
        A block decision, or None to allow the stop.
    """
    marker = marker_path()
    if not marker.exists():
        return None
    running = hook_input.get("background_tasks") or []
    if any(task["type"] == "subagent" for task in running):
        return None
    last_head, start = marker.read_text(encoding="utf-8").split()
    head = git("rev-parse", "HEAD")
    left = eligible(start)
    if not left or head == last_head:
        marker.unlink()
        return None
    marker.write_text(f"{head} {start}\n", encoding="utf-8")
    reason = (
        f"workflow-drain is not finished. Tasks older than {start} are left: "
        f"{', '.join(left)}. Dispatch the next subagent as the skill says."
    )
    return {"decision": "block", "reason": reason}


def main() -> None:
    """Run the hook, or the start or stop command."""
    match sys.argv[1:]:
        case ["start"]:
            start = datetime.now(UTC).strftime("%y%m%d-%H%M%S")
            marker_path().write_text(
                f"{git('rev-parse', 'HEAD')} {start}\n", encoding="utf-8"
            )
            print(start)
        case ["stop"]:
            marker_path().unlink(missing_ok=True)
        case []:
            if decision := guard(json.load(sys.stdin.buffer)):
                print(json.dumps(decision))
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    main()
