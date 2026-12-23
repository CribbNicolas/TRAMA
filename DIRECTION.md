# Direction

This page comes before everything else in the repository: before the pillars, the stages and the records. It says where the project is going and why it should exist. Anything that contradicts it is wrong or out of date. It is the creator's direction, written down after five rounds of review and the discussion that followed.

## The idea

Software is going to be written by AI. The languages it is written in today were designed for a person typing in an editor and for a machine that executes. Nobody designed one for the third party that now does most of the reading and writing.

**TRAMA is meant to be the best medium between an AI and a program**: a language optimised for a model to read and to write, with people reviewing. It lives in a repository as the source of truth. It has no engine of its own: a command turns it into packaged, compiled, working code in an existing language, which the developer chooses. TypeScript has no runtime either; the difference is that TRAMA has meanings of its own and more than one possible output.

## Why not ask the agent for Rust, TypeScript or Python directly?

This is the question that decides whether the project is worth anything, and the answer is where its value is. Models already write those languages well; on small tasks nothing measured so far shows that a new language saves anything, and none of the answers below is proven. They are the bet, each with the place where it will be measured.

| What an agent pays for today | What TRAMA does about it |
|---|---|
| **Reading to find out where to write.** In a repository most of what an agent spends goes on reading files and bodies, much of it not needed for the change (measured on public trajectories: an ideal surface that knew the change would have shown a tenth or less of what was read; a ceiling, not a saving, [annex K](docs/research/annexes/K-The-ceiling-of-reading-less.md)) | The agent asks the program by writing a short piece of code and gets back only the answer. A signature is meant to be a complete contract: types, effects, failures, laws. The unit is a definition, never a file ([ADR-0020](spec/adr/0020-a-code-first-tool-surface.md)) |
| **Failures that are slow and expensive.** A compiler's message is long and written for a person; many mistakes only show when the program runs, or never | A wrong program is refused before it runs, as often as the language can manage. An answer is built for a model: bounded in size, naming what was found and what was expected, carrying the fix; a fix that is certain is applied |
| **Deciding what the task never asked.** Ownership and lifetimes in one language, the plumbing of errors in another, layout, boilerplate | The model writes the plain version. What is copied, what is shared, how a failure travels and how the result is laid out are decided at translation, which costs the model nothing |
| **Programs that run and are wrong.** A value changed through a second name, an absent value, an exception no signature mentions, a number that silently overflows or loses precision, a name that does not exist | Values without aliasing, failures in the signature, integers that stop on overflow, a closed world of names. These are meanings, and no linter over another language gives all of them |
| **A syntax that is an accident of history.** Each language spells each construct the way its past made it | For each construct, the best spelling that exists in any language, chosen by measurement. A first table shows a type with two cases costing 35 tokens in one spelling and 75 in another, and no language cheapest throughout ([SPELLINGS.md](docs/research/data/tokens/SPELLINGS.md)) |
| **Tests that prove nothing**, or that are edited until they pass | Laws are part of the program, run on every change; a law that is weakened or removed together with the code it covers is reported as that |
| **A repository tied to one language** | The source is neutral. Rust is the first output; the same program should later give the same results on another |
| **Trust.** A person cannot review everything an agent writes | A person reviews signatures, effects and laws. What a change can touch is known before it runs |

**What the existing languages have and TRAMA does not**: their ecosystems, their tools and their place in every model's training. The answers are translation with access to a target's ecosystem ([ADR-0021](spec/adr/0021-using-a-targets-ecosystem.md), open), a reference small enough to serve on demand, and an open licence, so that the language can become something future models already know.

## The concepts that set the course

1. **The gain is in the input.** The least that is precise and readable. A model given exact, short input answers better and faster and keeps a clean context. Everything else follows from this.
2. **The language is the medium, not the engine.** Source of truth in the repository; translated by a command; specified without reference to any target.
3. **The author and the reader is a model.** The text is made to be practical for it, and need not be tidy or readable for a person. A person reviews through a view generated from the text, which must say faithfully what the program does. Practical is what makes a model spend less and err less, by measurement; it is not the same as short.
4. **Failures are fast and cheap.** What leads the project is the cost of the correction loop: how many iterations a solution takes and what each adds to the context.
5. **Read less.** A signature that says everything; a program that can be asked; nothing shown twice.
6. **New meaning, the best existing spelling.** Novelty goes into what programs mean. The syntax is a merge of the best of every language, decided by measurement in this order: it cannot silently mean something else; models write and read it reliably; it costs fewest tokens.
7. **Fit to frontier models, not to habit.** Not the creator's habits, not a reviewer's, not a model's taste. Today's frontier is next year's floor, so what works with it now is a foundation.
8. **A language, and only a language.** No host, no platform, no framework. What tools a script may call and who approves them is another project.
9. **Stability first, optimisation later.** Meanings that make fast code possible are fixed now; making it fast, and shaving tokens, come when the shape is right.
10. **Measure loosely, then strictly, and always against something.** Building teaches more than analysing, so the first tests are coarse; every figure is a ratio against the same task in another language; complexity follows results; the conditions for stopping are written down.
11. **An open standard is the aim.** One language every model can use, under Apache-2.0, built so that anyone can contribute and with every source of an idea credited.

The three pillars of [TRAMA-00](spec/TRAMA-00-Principles-and-Scope.md) are how this direction is judged: less of the model's time, significantly fewer tokens, code of a high standard.

## What is not shown yet

Said plainly, so that nobody mistakes the direction for a result.

- Nothing translates TRAMA; a small evaluator runs the answers of the coarse tests and is only their judge. What has been measured is text, public trajectories of agents in Python (annex K) and small runs of one model. In the first where it wrote TRAMA, all 22 answers parse, at 2.7 times the tokens of Python, most of it thinking ([docs/eval](docs/eval/README.md)); all 22 are right. Hebra, the lighter language that came out of it, generates 1.28 times Python at high effort and 1.22 at low, on 22 small tasks, as much as Rust where both were measured, with every answer right ([T-027](docs/tasks/T-027-the-cost-of-writing.md)). That is still more than Python. On changes to programs that exist it costs 1.31 times Python in all, and neither language makes an error there, so no loop is made cheaper ([T-029](docs/tasks/T-029-changes-to-programs.md)).
- On small tasks current models solve almost everything in Rust for a little more than Python costs them. TRAMA's text was shorter than Rust's where a program is a pipeline or carries a law, and longer where it needs arithmetic the prelude lacks.
- The claim is therefore made where a language has leverage: in the correction loop and inside a repository. Whether it holds there is what stages 1 and 2 measure.
- The project stops after three months without a favourable measurement on some pillar, or after two reviews of its foundations each followed by a failed gate.

## Opportunities seen so far

Each is recorded where it can be picked up; the complete register, with where every idea came from, is [docs/review/IDEAS.md](docs/review/IDEAS.md).

- **A code-first surface**: the program is asked and changed by code, in one round trip ([ADR-0020](spec/adr/0020-a-code-first-tool-surface.md)).
- **A card per definition**: signature, effects, failures, its laws as written, one filled example, and a hash of that interface apart from the hash of the body, so that "unchanged" is an answer.
- **Answers as part of the language**: every diagnostic at once, with its fix, within a budget of tokens.
- **Updating in place** with the meaning of values, which is both shorter to write and free of copies ([ADR-0019](spec/adr/0019-in-place-update-and-static-ownership.md)).
- **A large prelude kept as data**: most of the distance to Python in the first counts was library, not notation.
- **A tournament of spellings**, construct by construct, including the layout: indentation cost 37 tokens where braces cost 44.
- **Asking models what a program means**, not only whether they can write it: where habit and the language disagree is where silent errors come from.
- **Effects known before a run**, which is what a host for tools needs from a language; that host is a separate project.
- **More than one target**, and WebAssembly through the first.
- **Models that learn the language**: once it is public and used, the cost of carrying its reference disappears.
- **Evidence that a new language is a cost and not a wall**: agents are reported to have built systems of thousands of lines in a language about as new as this one would be (a reviewer's reading, recorded in ADR-0018 and not yet checked at its source).
- **What models are good and bad at** as a design input, revisited with each generation ([annex I](docs/research/annexes/I-What-models-improve-at-and-what-they-do-not.md)).

## Where decisions are kept

- What the creator has decided, and what is still open: [TRAMA-00, "Decisions"](spec/TRAMA-00-Principles-and-Scope.md).
- Why each thing was proposed: the records in `spec/adr`, each with its status.
- What to do next: [AGENTS.md](AGENTS.md) and [docs/before-implementation.md](docs/before-implementation.md).
- What review found: [docs/review](docs/review/README.md).
