# Expectation: does Python fail when a program grows?

Written and committed before any call ([T-028](../../../tasks/T-028-errors-and-iterations.md), part 1). Opus 5.5 at high effort, Python, three problems, 18 checkpoints, one sample, one call each, no tools and no feedback.

- **Checkpoints that pass every new test: 8 of 18** (5 to 12). Opus 4.7 passed 20.9% in the source, as an agent, on all its problems; these three are pure and short, and the model is newer.
- **Checkpoints that pass every test, new and old: 5 of 18.** An error stays in the program and is counted again at each checkpoint after it.
- **The gate: at least 6 of 18 fail a new test.** Then the set has errors to remove. Fewer, and it does not.
- **Of the causes, a quarter or less are of class B** (a checker would stop them), a quarter C, and half A or D. If B is above a third, types and exhaustive cases are worth more than thought here.
- About 90,000 output tokens; the programs end between 400 and 1,200 lines.
