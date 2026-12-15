# Round 4 data

Programs written by three Opus 5.5 subagents (samples `s1`, `s2`, `s3`), each a first attempt, standard library only. See [round-4.md](../../round-4.md) for what was counted and how.

- [kit](kit/): the 24 prompts of the census pilot kit ([tasks.md](kit/tasks.md), prose and signatures copied from `docs/eval/census/kit/prompts.json`), in Python and Rust. 144 programs.
- [state](state/): five tasks with state ([tasks.md](state/tasks.md)), in Python and Rust. 30 programs.

The Python and Rust files are research material: nothing in the repository runs them except the round-4 scripts in [tools](../../tools/).

## Source of the state tasks

The statements in [state/tasks.md](state/tasks.md) are adapted from five exercises of `exercism/problem-specifications` at commit `81954f93` (`bank-account`, `circular-buffer`, `linked-list`, `simple-linked-list`, `split-second-stopwatch`): their prose shortened and their operations renamed and given one encoding of results. That repository is under the MIT licence:

```text
The MIT License (MIT)

Copyright (c) 2014, 2019, 2021 Exercism

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

The repository's `THIRD_PARTY_NOTICES.md` does not list this yet, because this folder changes nothing outside itself; T-008 will add the same notice when it copies these exercises.
