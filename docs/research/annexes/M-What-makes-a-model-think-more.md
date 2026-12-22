# Research M — What makes a model think more

Target: TRAMA, a typed language whose programs AI agents write. For [T-027](../../tasks/T-027-the-cost-of-writing.md): in run `trama-first` the same model on the same tasks generated 4.1 times the thinking tokens in TRAMA that it did in Python (19,206 against 4,697), and that is 79% of what TRAMA cost beyond Python.

Tags: **VERIFIED** (source fetched and the passage read, URL below), **MEASURED** (our runs, by a script or a count over `calls.jsonl`), **REPORTED** (from a machine-made summary of the later part of a long page, not read word for word: to be read before anything rests on it), **INFERRED**.

**Nothing found measures the reasoning tokens of a model writing a language it does not know.** What follows bears on the question from the side.

## 1. What our own run says

MEASURED on `docs/eval/runs/trama-first`.

- **Python was answered with no thinking at all in 11 of 22 answers, Rust in 6, TRAMA in none.** On six of the eleven tasks part of the gap is therefore between thinking and not thinking, and not between thinking more and less.
- **The excess is not a fixed toll for learning the language.** It grows with the task: it correlates 0.83 with what the same task made the model think in Python, and goes from 152 tokens (`isogram`) to 1,772 (`camicia`), per task, on average.
- **It did not buy correctness that Python lacked**: every answer in the three languages is right.

So "it does not know the language" is at best part of an explanation. It does not say why the cost would grow with the task.

## 2. What the provider documents

VERIFIED [1][2][3].

- **Effort.** For Opus 5.5 thinking cannot be turned off and effort is "the primary control for how much the model reasons". Its default is `medium`; **our protocol uses `high`**, at which the model thinks "on most requests that gain from it, and deeply on complex ones". At `medium` it "can skip thinking on routine questions".
- **A long system text.** The one trigger the pages name: thinking more often than wanted "can happen with a large or complex system prompt". Our TRAMA arm carries 2,300 tokens there and the Python arm one line.
- **Wording.** They give a line for less thinking, "When in doubt, respond directly" among it, and warn that wording is less reliable than effort and that less thinking can lower quality.
- **Long conversations.** Thinking per request "tends to drop as a conversation grows".
- **Seeing it.** For Opus 5.5 the text of the thinking is omitted unless the request asks for a summary (`display: "summarized"`), a field of the API. The reference of Claude Code's command line shows no flag for it. A summary costs nothing more.

## 3. What studies found

- **The work asked for, not the length of the prompt** [4]. Six open models, 24 small coding tasks. Asking for several approaches multiplied reasoning by 2.4 to 7.4, asking for deep thinking by 1.6 to 2.2 and for certainty by 1.3 to 1.9; "a longer prompt that merely restates the task does not reproduce these effects" (VERIFIED). Misleading hints gave 2.61, an ambiguous scope 1.44, irrelevant context 1.03; bounding the scope and saying when to stop, 0.48 to 1.16 (REPORTED).
- **A first guess that the reasoning contradicts** [5]. The model forms an early guess, and when its reasoning conflicts with it, it reflects in excess. Removing the question after that point shortened redundant reasoning by 31% to 53% (VERIFIED; mathematics and logic, open models). INFERRED for us: a language that looks like Rust and Python and differs in small rules would provoke this conflict at every such rule.
- **Constraining the answer can raise the hidden part** [6]. Of 19 one-line constraints, 5 made a small model reason more. "Return JSON" gave 1.14 while the answer fell to 0.24; "do not overthink it" gave 0.95 (VERIFIED; a 4-billion model, questions and summaries, no code).
- **A grammar made for models** [7]. SimPy, Python without what only people need, saves 8.6% to 34.7% of the text depending on the tokenizer, 10.4% on GPT-4's. **The models had to be trained on it**: with half of the training data in the new grammar they were still behind Python (VERIFIED; small models of 2024, trained, not shown a reference). It does not measure reasoning.
- **Languages with almost no training data** [8]. On five esoteric languages, with the documentation in the prompt, frontier models solve 0% to 11% of tasks they solve in Python; adding examples to the documentation gained 0.8 points on average (VERIFIED). These languages are made to be hard; TRAMA, at 22 of 22, is nothing like them. INFERRED: looking like known languages is what makes TRAMA writable at all.

## 4. The candidate causes

Each has a prediction that another does not make, so that a test can discard it.

| | Cause | What it predicts |
|---|---|---|
| C1 | **Effort**: `high` spends wherever thinking could help | At `medium` and `low` the ratio to Python falls, not only the totals |
| C2 | **The long system text** makes the model think, whatever it says | Python with a reference of the same length thinks more too |
| C3 | **No verifier**: with nothing to check its answer, the model runs the program and the grammar in its head | Told that a parser and the examples will check it and that errors come back, it thinks less |
| C4 | **Rules against habit**: 22 sentences of the reference forbid something or make it conditional; each is a doubt while writing | A reference that shows and does not forbid costs less, with the same language |
| C5 | **Decisions the language asks for** and Python does not: `Nat` or `Int`, `let` or `var`, laws, layout | Fewer decisions cost less, with the same reference style; the excess grows with the program |
| C6 | **Unfamiliarity itself** | It falls along a conversation, task after task, faster than in Python |
| C7 | **The program is written twice**, drafted in the thinking and copied in the answer. Added after reading five summaries of the thinking (T-027, part 2) | Told not to draft, it thinks less, by about the size of the program |

The growth with the task fits C3, C4 and C5, which act on every line, better than C2 and C6, which would act once (INFERRED).

**Tested** in run [`cost-cause`](../../eval/runs/cost-cause/RESULT.md): C2 is discarded; C1, C4, C6 and C7 each lower the cost; C3 is not shown; C5 is left for part 3.

## 5. What it says about a language for models

INFERRED, from the above.

- **Short text is not the lever.** The text without laws is already 1.12 times Python. A denser spelling saves a part of the smaller half and, being less familiar, may enlarge the greater.
- **What a model does not have to decide or check costs nothing.** That favours one obvious type for whole numbers, forms accepted as habit writes them, and a checker that answers fast, over a terse grammar.
- **Reading by people can be served by a view** generated from the text, so it need not decide the spelling.

## Sources

1. Effort, Claude Platform Docs. https://platform.claude.com/docs/en/build-with-claude/effort
2. Adaptive thinking and its configuration, Claude Platform Docs. https://platform.claude.com/docs/en/build-with-claude/thinking/adaptive, https://platform.claude.com/docs/en/build-with-claude/thinking/reference/configuration
3. Prompting best practices, Claude Platform Docs. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
4. Weinberger and Hozez, Prompt-Induced Waste in Coding Agents. https://arxiv.org/html/2608.01347
5. Dang et al., The First Impression Problem, ICLR 2026. https://arxiv.org/pdf/2505.16448
6. Li et al., Shorter Answers Do Not Imply Less Generation. https://arxiv.org/html/2612.33786
7. Sun et al., AI Coders Are Among Us, ISSTA 2024. https://arxiv.org/pdf/2404.16333
8. Sharma and Chopra, EsoLang-Bench. https://arxiv.org/html/2603.09678
