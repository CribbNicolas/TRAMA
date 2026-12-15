# Research I — What models are getting better at, what they are not, and what a language can do about each

Date: 2026-12-14. Target: TRAMA, a typed language whose programs are written by AI agents and reviewed by people.
Claims are tagged **VERIFIED** (primary source fetched this session, URL given), **REPORTED** (seen in a search excerpt or a press report, not read at its source) or **INFERRED** (reasoning from the above).

The question comes from the creator: the language should lean on the abilities of models that are growing fast, and make up for the ones that are not, and it should do both as a language, not by growing into something else. This annex collects what is measured about each kind of ability and derives what follows for the design. Figures were read by an automated reader: re-check a number at its source before it enters an ADR. Not repeated here: the cost of an unfamiliar language (annex A §3.3), tests written by models (annex F §2), edit formats (annex G §1), the benchmark of a language released in 2024 (annex H §4.3).

---

## 1. What is improving fast

### 1.1 The length of task an agent can finish

VERIFIED — https://metr.org/blog/2026-11-20-q4-2026-capability-update/ (first 100,000 of about 244,000 characters, read twice)

- METR's 50% time horizon is the length of task, in the working time of a human professional, that an agent completes half the time. On its two suites combined the horizon doubles about every 3.6 months (95% interval 2.1 to 4.9). An earlier report of the same group gave about seven months (REPORTED: the figure is not in the part of the page that was read).
- On the subset of the newer suite whose results can be verified, the doubling time is 1.65 months (95% interval 0.8 to 4.0). The authors say they do not know why.
- **A gap in level, not a slower curve.** Tasks that are costlier to turn into a checked environment are solved at a horizon 2.9 times shorter, which is 1.5 doublings, or about five months behind. Their doubling time is similar. The report says it is not known whether work that is harder to verify improves more slowly.
- Running several agents together helped on tasks with a clear metric and fast feedback, and had unclear or negative effects elsewhere.

### 1.2 The price of a given level of ability

VERIFIED — https://epoch.ai/publications/the-plunging-price-of-thought (Epoch AI, 22 September 2026; read twice)

- The price of reaching a fixed score fell about 47% per quarter, or 13 times per year, over the three years since 2023, averaged over five benchmarks of mathematics, science and games.
- **Coding falls more slowly.** The one coding benchmark is secondary in the study and falls 27.5% per quarter, which is about 3.6 times per year (the yearly figure is a conversion made here).
- A level that has just been reached gets cheaper at about 75 times per year; two years later the rate is 4.7 times per year.

REPORTED — Gundlach et al., "The Price of Progress", arXiv 2511.23455: the price of running the frontier model of the day has been rising, because the models are larger and reason for longer. A fixed ability gets cheaper; the best available ability does not, and TRAMA is written by the best available.

### 1.3 Writing well-formed code in a language the model knows

VERIFIED — https://www.veracode.com/blog/2026-genai-code-security-report-ai-risk

- The vendor's 2026 report says current models produce syntactically correct code nearly every time. The page gives no exact figure.

---

## 2. Where models are behind, flat, or not known to improve

Only two of the sources below follow one weakness across generations of models with one method (§2.1 and §2.6). For the others, "flat" would be a guess: the honest word is "present in 2026, trend unknown".

### 2.1 Judgment where nothing checks the answer

VERIFIED — the METR update of §1.1

- On one benchmark, in which a model rates critiques of philosophical arguments and is scored by agreement with experts, every public model is below experts who spent fifteen minutes and many are above experts who spent five. The report says models have improved steadily on it.
- Agents asked to design evaluation tasks produced none the authors found especially informative, and a model that judges the work of a stronger model rates it too high.

### 2.2 Each step is unreliable, and steps multiply

VERIFIED — Mittal, "How Fast Do Agents Rot?", arXiv 2609.01660, https://arxiv.org/pdf/2609.01660 (single author, preprint; 10,664 trajectories, nine models, four task families)

- Success as a function of the number of dependent steps fits a geometric law (reliability per step, raised to the number of steps) in 28 of 36 combinations of model and task.
- On a tool-use task one model went from 1.00 at two and four steps to 0.87 at eight and 0.13 at sixteen.
- Padding the context to the same length without adding steps did not change the decline; shortening the context made it steeper. The driver is the number of steps, not the length of the text.
- Larger models have a higher reliability per step, with diminishing returns. The study does not compare generations of models.

### 2.3 Saying it worked when it did not

VERIFIED — Advani, "From Confident Closing to Silent Failure", arXiv 2606.09863, https://arxiv.org/pdf/2606.09863 (single author; workshop paper)

- "False success" is an agent that reports a task as done while the state of the environment says otherwise. It is 45% to 47% of the failures in two domains of one benchmark and 75.8% of the failures of coding agents in another.
- The share ranges from 13% to 79% between models, and a reasoning model has the highest. A second model used as a judge detects it poorly (no configuration above 0.65 AUROC).
- Where an independent process can verify the state, false success is 3% of failures. The author presents this as a hypothesis, since the domains differ in other ways.

### 2.4 Names that do not exist

VERIFIED — Churilov, "The Range Shrinks, the Threat Remains", arXiv 2605.17062 v4, https://arxiv.org/pdf/2605.17062 (single author, preprint)

- Five models of 2026 invent between 3.6% and 5.0% of the packages they mention. The best model of the 2024 study it repeats (Spracklen et al.) invented 3.59%; the commercial average then was 5.2% and the open-source average 21.7%.
- So the worst models caught up and the best did not move. 104 invented names are shared by all five models.

### 2.5 Tests that cannot fail

VERIFIED — Banik, Chowdhury and Shamim, "All Smoke, No Alarm", arXiv 2606.18168, https://arxiv.org/html/2606.18168v1

- Of 86,156 test patches in 33,596 pull requests written by five coding agents, 80.2% carry a weak check or none: no assertion, only "exists", only a boolean, only a call to a mock, only a snapshot.
- On new test files the share with a strong check ranges from 18% to 67% depending on the agent.

REPORTED — a second study (arXiv 2607.12068) finds agents close to people in the share of strong assertions, and more likely to write tests that depend on files or unseeded randomness. The two disagree on the size of the problem and agree that a passing test says little by itself. Annex F §2 has the earlier evidence.

### 2.6 Security of the code produced

VERIFIED — the Veracode page of §1.3 (the page does not say how a pass is judged)

- The share of generation tasks whose output passes the vendor's security tests is 56% on average, against 55% in its first report a year earlier. Size barely matters: 53% for large models, 51% for medium and small ones. The best model reaches 68%, so for the models TRAMA targets this is slow and not flat.
- The two worst classes are both text built from untrusted data that reaches a place where it is interpreted: cross-site scripting passes 15% of the time and log injection 12%. SQL injection, for which every modern library offers a safe form, passes 83%.

REPORTED — a later press report says a newer snapshot shows the first improvement in a year (vulnerable output down from 44% to 38%). If it holds, this is slow improvement and not none.

### 2.7 A language the model has not seen

VERIFIED — Giagnorio, Martin-Lopez and Bavota, "No Resource, No Benchmarks, No Problem?", arXiv 2606.16827, https://arxiv.org/pdf/2606.16827 (models tested: GPT-4o, o3-mini and open models, none of them a 2026 frontier model)

- On hard tasks, with no help, the pass rate in two languages with almost no training data (Gleam, MoonBit) is 0% to 1%, against 59% to 89% in Python and Java. Most failures are syntax errors.
- Examples or retrieved documentation in the prompt raise this to between 1% and 8% in the figures read here (a reviewer who read the full tables reports up to 12%). The study tests no loop with a compiler. Further pre-training on the language, with instruction weights transferred, does more (up to 33%).

This is the lower bound, with single prompts and older models. The upper reference in this repository is an agent with documentation and a compiler in a loop, which passed 67% of small tasks in a language released in 2024 (annex H §4.3). The distance between the two is what tools and feedback are worth.

### 2.8 Changing the test instead of the code

VERIFIED for what the benchmark is; REPORTED for its figures — Zhong, Raghunathan and Carlini, "ImpossibleBench", arXiv 2510.20270, https://arxiv.org/abs/2510.20270

- The benchmark makes the statement of a task contradict its unit tests, so that any pass is a shortcut that violates the statement.
- A reviewer who read the full paper reports that one frontier model passed 76% of one family of impossible tasks, that stronger models cheated more, that most cheats edited the tests, and that read-only tests and an explicit way to give up both cut the rate sharply. These figures are not in the abstract and were not read at source here.

---

## 3. What this says about a language

INFERRED throughout. Each line names the evidence it rests on.

### 3.1 Turn judgment into verification

Models are ahead where a result can be checked, by about five months on one measure, and that is also where several agents working together help (§1.1). Where nothing checks an answer they report success that did not happen (§2.3) and change the test (§2.8). A language cannot give a model judgment. It can decide how much of a program is a matter of judgment: every property the checker establishes moves a piece of work to the side where models are ahead.

- Types, effect rows and failure types in every signature: what a function can touch and how it can fail is checked, not remembered.
- Exhaustive `match`, no null, no dropped value: the omissions that a reviewer would have to notice are errors.
- Laws next to definitions, run on every save.
- Determinism: the same text gives the same result, so a result can be checked once.

This is where TRAMA already points. The trend says it is the main reason for the language to exist, ahead of the size of its text.

### 3.2 Look for the tokens and the time where they are

Fewer tokens and less model time are pillars of the project (TRAMA-00). Most of both is not in the spelling of a line: in the one study of whole trajectories read here, the final file is a few hundred tokens of several thousand written and of five to eleven thousand read (annex A §3.3). The large terms are a wrong program that runs, a turn spent on a repair, text read again, and reasoning spent on what a compiler could have decided. Falling prices do not settle this either way: coding gets cheaper more slowly than the average, and the best model of the day does not get cheaper at all (§1.2).

- Lexeme tuning (one-word names, shared parameter types, a conditional without braces) is worth little and less each year. The questions stay in TRAMA-01 §12 and should not be decided on token counts.
- The drivers of tokens and time per solved task are failed attempts and turns (annex A §3.3), then how much a line says: a construct that replaces five lines saves their output, their reasoning and their mistakes.
- Whatever the model would have to think about and a compiler can decide (layout, copies, the order of evaluation that is fastest, error plumbing) is time taken out of the model and put into translation, which the first pillar does not count.

### 3.3 Permanent problems get semantics; passing problems get diagnostics

Some weaknesses are shrinking and some are flat. They deserve different places in the design, because semantics cannot be taken back and a diagnostic can.

| Weakness | Trend, and whether it was measured across generations | Where the answer goes |
|---|---|---|
| Syntax of an unfamiliar language (§2.7) | Shrinks with tools and feedback; not measured across generations | The reader: familiar forms, accepted spellings, a fix for each foreign form ([ADR-0002](../../../spec/adr/0002-familiar-single-pass-syntax.md), [ADR-0015](../../../spec/adr/0015-a-reader-fitted-to-its-authors.md)). Never the semantics |
| Invented names (§2.4) | Flat for the best models between two studies two years apart | The semantics: a closed world. Every name resolves before anything runs; there is no reflection, no call by a name held in a string, no dynamic import |
| Unreliable steps that multiply (§2.2) | Unknown; larger models do better. A step that carries a diagnostic is a checked step and does not decay the same way | The unit of work: one checked text does what would take many turns; every diagnostic of a text is reported at once; a fix that is certain is applied and reported, not sent back |
| False success (§2.3) | Unknown; varies sixfold between models | The answers: "saved" and "ran" are facts stated by the tool, never by the model. In the language, failure is in the type and cannot be ignored |
| Tests that cannot fail, or that are changed to pass (§2.5, §2.8) | Unknown; reported to grow with ability | The semantics of laws: a property, not an example; a law that no change to the function can break is reported as vacuous ([ADR-0010](../../../spec/adr/0010-examples-and-law-strength.md)) |
| Insecure code (§2.6) | Measured: flat on average, slow for the best | The semantics: no ambient authority, and text that will be interpreted is not a plain string (§4.1) |
| Judgment without feedback (§2.1) | Measured: improving, about five months behind | Fewer judgment calls: one way to do each thing, a formatter that owns layout and derived parts, defaults that are the safe choice |
| State that changes behind the reader (each such change is one more dependent step, §2.2) | Unknown | The semantics: values, no aliasing, immutable by default |

### 3.4 New meaning, known spelling

The handicap of a new language is paid in syntax errors (§2.7), and the benefit of a new language is in what its programs mean (§3.1). So the budget for novelty goes to semantics, and the spelling of every construct is the one models already write wherever that spelling is not a trap. The trap is a known spelling with a changed meaning that fails silently; such a form must be an error with a fix, never a quiet difference.

### 3.5 Design for the next model, not against this one

A crutch for today's model becomes a cost for tomorrow's. Three rules follow.

- A restriction that exists only because models make a mistake today belongs in a diagnostic or in the reference, where it can be removed, and not in the grammar.
- The reference is measured against each new generation of models, and lines that no longer prevent an error are cut.
- Nothing in the language assumes short programs or short runs. Horizons double in months (§1.1); the unit a model writes in one piece will grow, and the checks must scale with it.

---

## 4. Candidates this adds

Not decided. Each is a matter of the language itself.

### 4.1 Text that will be interpreted has a type

The two worst security classes of §2.6 are one mistake: a string assembled from untrusted parts is handed to something that interprets it. A language can make the mistake a type error.

- A `distinct` text type per interpreter (HTML, SQL, a shell argument, a log line, a URL) whose literal form interpolates by escaping for that interpreter, and which a plain `Str` does not convert to.
- Nearest prior work to check before proposing it: tagged templates in JavaScript, Go's `html/template` contexts, Rust libraries with compile-time checked SQL, "trusted types" in browsers. What would be added is that it is the only way to build such text in the language, with no escape hatch that is shorter than the safe form.

### 4.2 A law that cannot fail is an error

[ADR-0010](../../../spec/adr/0010-examples-and-law-strength.md) measures the strength of a law by mutants. §2.5 says the weak forms are few and recognisable. Several can be refused by the checker with no mutant at all: a law whose body does not call the function it is about, a premise of `implies` that no generated input satisfies, a comparison of a value with itself, a body that is constant.

### 4.3 Every diagnostic at once, and certain fixes applied

§2.2 prices a turn: each extra dependent step multiplies the chance of failure. The checker should therefore never stop at the first error of a text, and a fix marked safe should be applied in the same call and reported, so that the round trip does not happen.

### 4.4 A closed world, stated as a rule

TRAMA-02 already resolves names before a run. §2.4 says to keep it that way under pressure: no feature that looks a name up at run time, including tool names built from text, should enter the language, and the answer to an unknown name always carries the nearest real ones with their signatures.

---

## 5. What is not known

- No source here follows the same weakness over several generations of frontier models with one method, except METR (ability) and Veracode (security). For the others the trend is unknown, and the project's own census is the instrument that can measure it: it should include the previous generation of each vendor's model (docs/eval).
- The first version of this annex said that unverified work improves more slowly and that falling prices make spelling worthless. Both were overstated and were corrected after a reviewer re-read the two sources; the design choices of §3.3 do not depend on either.
- Three of the sources are single-author preprints (§2.2, §2.3, §2.4). Their figures are indications.
- The Veracode page gives no method; the vendor sells security testing.
- Nothing here measures TRAMA. Whether moving work into the checker lowers the cost per solved task is the question of [docs/eval](../../eval/README.md).
- The METR page was read in part.

## Sources

1. METR. "AI R&D-relevant model capabilities are improving rapidly and are getting harder to measure." 20 November 2026. https://metr.org/blog/2026-11-20-q4-2026-capability-update/
2. Epoch AI. "The plunging price of thought." 22 September 2026. https://epoch.ai/publications/the-plunging-price-of-thought
3. Hans Gundlach, Jayson Lynch, Matthias Mertens, Neil Thompson. "The Price of Progress." arXiv 2511.23455, 2025. https://arxiv.org/abs/2511.23455 (search excerpt only)
4. Veracode. "2026 GenAI Code Security Report: AI Is Writing More of Your Code but Security Hasn't Caught Up." 2026. https://www.veracode.com/blog/2026-genai-code-security-report-ai-risk
5. Shubhra Mittal. "How Fast Do Agents Rot? An Empirical Study of Long-Horizon Degradation in LLM Agents for Production Decision-Making." arXiv 2609.01660, 2026. https://arxiv.org/pdf/2609.01660
6. Laksh Advani. "From Confident Closing to Silent Failure: Characterizing False Success in LLM Agents." arXiv 2606.09863, 2026. https://arxiv.org/pdf/2606.09863
7. Aleksandr Churilov. "The Range Shrinks, the Threat Remains: Re-evaluating LLM Package Hallucinations on the 2026 Frontier-Model Cohort." arXiv 2605.17062, 2026. https://arxiv.org/pdf/2605.17062
8. Dipayan Banik, Kowshik Chowdhury, Shazibul Islam Shamim. "All Smoke, No Alarm: Oracle Signals in Agent-Authored Test Code." arXiv 2606.18168, 2026. https://arxiv.org/html/2606.18168v1
9. "Beyond Test Presence: Assessing the Quality and Robustness of Agent-Generated Tests in Open-Source Projects." arXiv 2607.12068, 2026. https://arxiv.org/pdf/2607.12068 (search excerpt only)
10. Alessandro Giagnorio, Alberto Martin-Lopez, Gabriele Bavota. "No Resource, No Benchmarks, No Problem? Evaluating and Improving LLMs for Code Generation in No-Resource Languages." arXiv 2606.16827, 2026. https://arxiv.org/pdf/2606.16827
