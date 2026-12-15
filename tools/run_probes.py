#!/usr/bin/env python3
"""Parses each probe of docs/research/data/census/probes on its own and prints which the grammar rejects.

The probes are forms that other languages make habitual. They are a seed for the census of
stage 0.5 (docs/eval/README.md), chosen to look for failures: the share that fails says nothing
about how often a model writes them.

Usage: python3 tools/run_probes.py [repository root]
"""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_examples  # noqa: E402


def main(argv: list[str]) -> int:
    root = pathlib.Path(argv[1] if len(argv) > 1 else ".").resolve()
    probes = sorted((root / "docs/research/data/census/probes").glob("*.probe"))
    rejected = 0
    print("| Probe | Result | Message |\n|---|---|---|")
    for path in probes:
        try:
            check_examples.parse(path.read_text(encoding="utf-8"))
            print(f"| `{path.name}` | parses | |")
        except check_examples.SyntaxProblem as error:
            rejected += 1
            print(f"| `{path.name}` | rejected | {str(error).replace('|', chr(92) + '|')} |")
    print(f"\n{len(probes)} probes, {rejected} rejected, {len(probes) - rejected} parse")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
