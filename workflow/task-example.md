# Circular dependency detection in notion_snapshot.py
Priority: normal   ← normal | high. High jumps the pull queue; nothing else reads it.

## QA               ← agents add **Q:** + **A:**, empty or `[recommended] <answer>`; you answer in **A:**, or delete the flag to accept ("see Notes" for a long one); **Notes:** is free feedback
**Q:** Report cycles as errors or warnings?
**A:** Warnings - the board is often mid-edit.

**Q:** List every cycle, or stop at the first?
**A:** [recommended] Every cycle - one run then shows all there is to fix.

**Notes:** 

## Goal             ← the outcome in a sentence or two, not the steps
Flag tasks whose blocked-by chain loops back on itself.

## Context          ← pointers to files, not pasted content
- `notion_snapshot.py` - `build_graph()`
- `tests/fixtures/board.json` - the fixture board

## Plan             ← written by refine; numbered, each step about one session
1. `detect_cycles()` plus tests
2. Surface cycles in the snapshot output

## Done when        ← checkable; a command where possible
- [x] `uv run pytest tests/test_cycles.py` passes
- [ ] Snapshot of the fixture board lists the planted cycle

## Out of scope     ← what a session must not drift into
Fixing the cycles; other diagnostics.

## Log              ← one entry per plan step: date, what, evidence, then **Next:**
- 2026-10-31: added `detect_cycles()` and 3 tests. `uv run pytest tests/test_cycles.py` -> 3 passed. **Next:** step 2.

## Outcome          ← on completion: `Lesson: <do differently> (<file or skill>)`, or `Lesson: none`
