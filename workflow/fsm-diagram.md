# Workflow FSM

Folders are states; moving a file between them is a transition. Solid arrows are
agent steps, dashed arrows are human decisions - moved by hand, by
workflow-review on the human's word, or out of needs-review by workflow-refine
on a written answer - and thick arrows create a new task instead of moving one. "any state" is shorthand for 1-start, 2-refined and
3-in-progress, as the contract defines it. `lessons.md` is not a state: the retro notes one-off lessons there
until they recur. Rules live in `claude-md.template.md`; this is the picture.

```mermaid
flowchart LR
    S1["1-start"] -->|"refine + plan"| S2["2-refined"]
    S1 -->|"forward to another repo"| S4
    S2 -->|"claim"| S3["3-in-progress"]
    S3 -->|"next step"| S3
    S3 -->|"unattended, next step needs the human"| S2
    S3 -->|"Done-when verified"| S4["4-complete"]

    ANY(["any state"]) -->|"blocked / question / empty A / failed gate"| NR["needs-review"]
    ANY -.->|"shelve"| P["pause"]
    NR -.->|"every A filled in"| S1
    NR -.->|"shelve / decline"| P
    NR -.->|"abandon / forward"| S4
    P -.->|"resume"| S1
    P -.->|"abandon"| S4
    S4 -->|"retro"| S5["5-archive"]
    S4 ==>|"lesson task"| S1
    S4 -->|"watch a one-off"| L[("lessons.md")]
    L ==>|"second match"| S1
```
