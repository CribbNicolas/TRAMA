# Executable cases

Status: **proposed in review, not accepted, not executed**. Nothing runs TRAMA yet.

`cases.md` proposes an answer, with its reason, for each meaning that TRAMA-02 §3 leaves open: integer division and remainder, rounding, conversions, the text of a float, indexes into text, `trim`, `lower`, `lines`, `parse_nat`, the order of ties and repeats in lists; and one rule of the checker, that a `let` pattern always matches. `cases.trama` holds the same cases as 52 laws without parameters; it parses with `tools/check_examples.py`.

The prelude is to be defined by a table like this one, with its own data, and never by the library of a target (TRAMA-02 §3). These files are the first draft of that table. Where they disagree with TRAMA-02, TRAMA-02 is the current text and the difference is a decision waiting for the creator (TRAMA-00, decision 8).

More from the same review, in `docs/review/_records/round-5/work/J3`: 53 small programs whose meaning the specification does not determine, grouped by the missing rule, and the full rules proposed for ADR-0019.
