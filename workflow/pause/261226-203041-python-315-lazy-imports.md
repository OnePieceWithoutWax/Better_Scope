# Move to Python 3.15 and convert to lazy imports
Priority: normal

## QA
**Notes:** 

## Goal

Do the "Full migration" section of prompt 00: `requires-python = ">=3.15"` and PEP 810
`lazy import` for every heavy import.

## Context

- `prompt_que/00_python315_lazy_imports.md` - the full spec, including how to check PyPI for
  the wheel
- The fallback is in place: Python 3.14 with `__lazy_modules__` (2026-09-29).
- This repo is public: no NDA material, protocol-spec details or customer data in any
  task file, this one included.

## Plan

## Done when
- [ ] 

## Out of scope

## Log

- 2026-12-26: paused - blocked on DearPyGui: its latest release on PyPI today, 2.3.1, has no
  cp315 wheel. **Resume when:** PyPI has a DearPyGui release with a `cp315-win_amd64` or
  abi3 wheel.

## Outcome
