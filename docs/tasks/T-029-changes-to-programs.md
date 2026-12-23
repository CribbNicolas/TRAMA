# T-029: Changes to programs that exist

| | |
|---|---|
| Stage | 0.5 |
| Depends on | T-028 |
| Needs the creator | he approved this test, its rule and about 200,000 output tokens for it. What follows from a failed rule is his to decide |
| Size | one session |

## Why

Writing a program from nothing shows no saving and no error avoided ([T-028](T-028-errors-and-iterations.md)). What the language claims is the correction loop, and most work is on programs that exist: read, find the place, change it, break nothing. This test is made to decide, and not only to inform.

## The rule, agreed before any call

- **Hebra goes on along this road** if a change costs in total at least a quarter less than in Python, or if it clearly breaks fewer programs.
- **Otherwise the language is not polished further**, and the idea underneath is reviewed. One way out is to take what is of value (checking, reading by parts, good messages) to tools over Python or Rust, without a new language.

The figures that make it exact are in the [expectation](../eval/runs/change-opus/expectation.md).

## The test

`tools/eval/change.py`. The seven programs of the set `hard`, of 150 to 380 lines. For each, a change of 4 to 6 rules that touches several places and the types of the input, written by an author who knows nothing of the languages compared, and kept only when a second program, written blind, agrees with the author's on 304 inputs or an arbiter settles who is wrong.

The model gets the program, the change, the new types and four examples. It does not get the old statement, as nobody has it in a real repository. It answers with edits. Both languages have the same words, the same format of edits, the same bound on what is told back and the same three attempts; Hebra has its reference besides. The starting program in each language was written by Opus 5.6 and is right.

Judged on 40 changed inputs that the model does not see, and on 20 inputs of today for which nothing may change: those are the regressions.

## Choices, and why

- **Python has no type checker here.** That favours Hebra, whose checker is part of it. If Hebra passes the rule because of errors its checker finds, Python with a checker is the next thing to measure, before any conclusion.
- **The main total leaves out the reading of Hebra's reference**, since a model that knew the language would not need it. That too favours Hebra. The total with it is shown beside.
- **Reading by parts is not measured.** A program of 200 lines is read whole. A saving there would come from the tool that serves the parts, and the same tool can be made for Python.

## Result

**The rule is not met** ([results](../eval/runs/change-opus/RESULT.md)). Over 14 pairs Hebra costs 1.31 times Python in total (1.24 to 1.38), more in each pair, and both languages have 14 programs of 14 right at the first attempt, with nothing of today broken. By the rule the language is not polished further, and the idea underneath goes to review by the creator.

## Done when

The two runs are played and judged, the rule is applied as written, and the creator has the result.
