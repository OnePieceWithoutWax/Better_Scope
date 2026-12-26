# Verify the decoder on a real scope and by hand in the GUI
Priority: normal

## QA
**Notes:** 

## Goal

Work through what prompts 00-07 left unverified: they were tested only on synthetic data
and fake instruments, or built on assumptions.

## Context

- `prompt_que/follow-up.md` - the checklist, seven sections: sample files needed (1), needs
  a real scope (2), by hand in the GUI (3), limitations to accept (4), outside blockers (5),
  live decode on an MSO4/5/6 (6), digital channels with a TLP058 (7)
- Nearly all of it needs the human: at the bench for 2, 6 and 7, at the app for 3, a file
  or a decision for 1 and 4. Split it by what each part needs, and give the parts with
  nothing left to decide an `Attended:` line, so a drain passes them by.
- Section 5 is not part of this: 261226-203037, 261226-203038, 261226-203041 and
  261226-203042 hold the open prompts.
- This repo is public: no NDA material, protocol-spec details or customer data in any
  task file, this one included.

## Plan

## Done when
- [ ] 

## Out of scope

## Log

## Outcome
