# Before an implementation plan

The agenda that stood here was gone through with the creator. What he decided is in [TRAMA-00, "Decisions"](../spec/TRAMA-00-Principles-and-Scope.md), and the records carry their new status. This page keeps what an implementation plan still needs.

## What the creator said the language is

A language that lives in a repository as its source of truth, optimised for an AI to read and write, with no engine of its own: a command turns it into packaged, compiled, working code in another language, which the developer chooses. Rust is one such output and not part of what the language is. The aim is to bring the input an agent needs down to the least that is precise and readable, because that is where quality, speed and a clean context come from. The syntax is not "written like" any one language: for each construct, the best spelling that exists in any language, chosen by measurement, so that the result is the cheapest to read and to write that models handle reliably.

## What a plan for stages 0.5 and 1 has to contain

1. **The first measurements** (stage 0.5): the dozen tasks and where they come from; the one model and its effort setting; how a run is recorded so that tokens generated and what each iteration adds can be read off; the expectation, written first.
2. **The spellings**: the list of constructs to decide; the candidate spellings of each, from which languages; the three tests in order (cannot silently mean something else; written and read reliably; cost in tokens). The table in `docs/research/data/tokens/SPELLINGS.md` is the first look. Whether the layout is braces or indentation is one of the constructs.
3. **The checker** (stage 1): the Rust workspace; the parser that builds a tree; names; types, effects and failures; and above all what an answer looks like: its size limit, the fix it carries, which fixes are applied without asking.
4. **The tool surface** ([ADR-0020](../spec/adr/0020-a-code-first-tool-surface.md)): the study of prior work first; then the interface.
5. **The naive translator**: enough of Rust to run the tasks, every value copied where it might be shared.
6. **The yardsticks**: the same tasks in Python and in Rust, through the same scaffold.

## What it can leave for stage 2

- How a program uses a target's ecosystem, modules and the build ([ADR-0021](../spec/adr/0021-using-a-targets-ecosystem.md)).
- The store, laws with generators, the application that is the first strict test.
- The strict plan of [docs/eval](eval/README.md), whose thresholds are proposals until then.

## Two studies that can run now, with nothing built

- **Prior work for the tool surface**: code written against tool interfaces, interfaces built for agents, language servers, query languages over code, environments in which code is browsed by definition.
- **The ceiling of reading less**: on public trajectories of agents, how much of what was read was not needed for the change. Done: [annex K](research/annexes/K-The-ceiling-of-reading-less.md).

## What does not wait for the plan

The Rust workspace with a parser that builds a tree and the pass over names, tested against `tools/check_examples.py`; the prelude as one data file; the checks in continuous integration.
