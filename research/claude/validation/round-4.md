# Round 4, judged

[Round 4](../round-4.md): can the census see the update form ADR-0019 waits for?

**In short: every count reproduces, and the round's warning is the useful part: decided on the pilot kit alone, J3 §6 would read "update and return never appears" and choose the design without updated parameters on evidence that cannot show the alternative.** Its three classes of updating function should go into the census analysis as they are.

## What was rerun

- `r4_userdef_py.py` and `r4_mutret_rs.py` on all three samples of both corpora. Kit: no updating function the author defines, in Python or Rust, in any sample. State, Rust, per sample: 24 `&mut self` functions, split exactly as the round's table (for sample 1: 6 unit, 6 `Result<(), E>`, 5 flag, 6 value, 1 mutable borrow). State, Python: 19 updating functions per sample, with 7, 2 and 7 that return something (value plus flag, as the table splits them).
- `r4_exercism_ops.py` on exercism at `81954f93`: the eligible counts match T-008's.

## Method notes

- **One count the round leaves out.** The Python script also reports `updates_2nd`: in every sample one function changes a parameter other than the first. It is `_unlink(self, node)` in the doubly linked list, which rewires the neighbour node's links. That is an artefact of references, and in TRAMA the same program updates paths on a list of records (the round's finding 5 says as much), so it does not contradict J3 8.1. It should still be named rather than dropped silently.
- **The statements are not exercism's prose.** The round says each exercise was written "as T-008 would", but T-008 takes the statement from `instructions.md` "with nothing added", and the round's statements add rules exercism does not state (for `bank-account`, that a deposit or withdrawal of 0 or less is an error; exercism's instructions say nothing about amounts). For the shape of updating functions this does not matter. For [round 5](round-5.md) it does.

## Ideas

### Phase A includes state tasks with operations: refine

- **New?** Mostly not. T-008 already has a `state` family ("a structure changed by a sequence of operations") and already foresees that it may be the family that cannot be filled. The round says T-008's state family will contain these tasks.
- **What is new and worth keeping** is the negative half: the 24 pilot prompts cannot show the form at all (0 of 144). Whoever reads the J3 §6 question off the census must use the state tasks, not the kit.
- **To advance.** One sentence where docs/eval or T-010 analyses J3 §6: the evidence is the state family only.

### Count updating functions in three classes (returns nothing, can fail, returns a value): advance

- **New?** Yes.
- **Evidence.** Reproduced. In Rust, failure-only returns are 10 or 11 of 24 per sample, value returns 6; counting "returns something" without the split would inflate the shape J3 §6 is about by nearly three times.
- **Worth.** Prevents a wrong reading of the one measurement ADR-0019 is waiting for. Costs a column in the analysis.
- **To advance.** Into the census analysis plan for phase A.

### Until phase A has such tasks, keep J3 §8 over §6: advance, as a working assumption

- **Evidence.** 6 of 24 updating functions per Rust sample return a value, 4 of them forced by the exercise (`read`, `pop`, `shift`, `pop`). One model and five exercises, so it supports a working assumption, not a decision.
- **To advance.** It is the creator's call; the data are enough to state it as the assumption until the census says otherwise.
