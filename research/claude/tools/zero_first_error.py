#!/usr/bin/env python3
"""Round 2: where the repository's parser stops on the zero-reference samples.

For each sample program, prints the first syntax error that tools/check_examples.py
reports, and the share of characters that come after it in the failing programs.
Usage (from the repository root): python3 research/claude/tools/zero_first_error.py
"""
import pathlib
import sys

sys.path.insert(0, "tools")
import check_examples as ce  # noqa: E402

parsed = after = total = 0
for sample in "abc":
    for f in sorted(pathlib.Path(f"research/claude/data/round-2/zero/{sample}").glob("t*.lang")):
        src = f.read_text(encoding="utf-8")
        try:
            ce.parse(src)
            parsed += 1
        except ce.SyntaxProblem as e:
            lines = src.split("\n")
            prefix = "\n".join(lines[: e.line - 1]) + "\n" + lines[e.line - 1][: e.col - 1]
            after += len(src) - len(prefix)
            total += len(src)
            print(f"{sample}/{f.name} {e.line}:{e.col} {e.message}")
print(f"parsed {parsed}; characters after the first error: {after} of {total} ({100 * after / max(total, 1):.0f}%)")
