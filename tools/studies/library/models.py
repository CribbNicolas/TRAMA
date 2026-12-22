"""Hebra over Python for each model, on each set and on both together (T-028, part 2).

Usage:  python3 tools/studies/library/models.py       (reads the runs models-*, library, library-fixed, trama-first)
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "eval"))
import arms  # noqa: E402

RUNS = ROOT / "docs" / "eval" / "runs"
HEBRA = "trama@hebra-lib"


def of(name):
    return arms.read(RUNS / name) if (RUNS / name / "verdicts.jsonl").exists() else {}


def row(model, tasks, hebra, python):
    each = lambda arm: sum(arms.mean(c, "generated") for c in arm.values()) / len(arm)  # noqa: E731
    print(f"| {model} | {tasks} | {arms.ratio(hebra, python)} | {arms.ratio(hebra, python, 'seconds')} | {each(python):,.0f} | {each(hebra):,.0f} |")


print("| Model | Tasks | Tokens, Hebra over Python | Seconds | Python, tokens for a task | Hebra, tokens for a task |\n|---|---|---|---|---:|---:|")
haiku, one = of("models-haiku-confirm"), of("models-haiku-fixed-one")
row("Haiku 5.5", "11 new", haiku[HEBRA], haiku["python"])
if HEBRA in one and len(one[HEBRA]) == len(one["python"]) == 11:
    row("Haiku 5.5", "all 22", haiku[HEBRA] | one[HEBRA], haiku["python"] | one["python"])
for model, new, fixed, python in (("Sonnet 5.6", of("models-sonnet-confirm"), of("models-sonnet-fixed"), None),
                                  ("Opus 5.5", of("library"), of("library-fixed"), of("trama-first")["python"]),
                                  ("Opus 5.6", of("models-opus-confirm"), of("models-opus-fixed"), None)):
    python = python or fixed["python"]
    row(model, "11 new", new[HEBRA], new["python"])
    row(model, "11 first", fixed[HEBRA], python)
    row(model, "all 22", new[HEBRA] | fixed[HEBRA], new["python"] | python)
