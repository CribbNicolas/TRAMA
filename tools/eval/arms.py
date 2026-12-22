"""Compare the arms of a run (T-027): languages with a variant, `trama@low`, against the same tasks elsewhere.

Usage:  python3 tools/eval/arms.py RUN --base BASE_RUN [MORE]       (two run directories; it calls no model)

Tokens are those of a cell, corrections included. A ratio is the geometric mean over tasks of the
ratio of the means over samples, with its 95% interval (Student's t). Thinking is compared by its sum, since an
answer may have none. TRAMA answers count as right by judged.json (tools/evaluator/judge.py RUN --write).
"""

import argparse
import json
import math
from pathlib import Path

T95 = [0, 12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201]


def read(run: Path) -> dict:
    """{arm: {task: [the figures of each sample]}}."""
    lines = lambda name: [json.loads(l) for l in (run / name).read_text(encoding="utf-8").split("\n") if l]  # noqa: E731
    judged = json.loads((run / "judged.json").read_text(encoding="utf-8")) if (run / "judged.json").exists() else {}
    cells = {}
    for call in lines("calls.jsonl"):
        cell = cells.setdefault(call["cell"], {"generated": 0, "thinking": 0, "seconds": 0, "silent": False})
        thinking = call["raw"]["usage"].get("output_tokens_details", {}).get("thinking_tokens", 0)
        if call["attempt"] == 1:
            cell["silent"] = thinking == 0
        cell["generated"] += call["usage"]["output"]
        cell["thinking"] += thinking
        cell["seconds"] += call["seconds"]
    out = {}
    for verdict in lines("verdicts.jsonl"):
        right = verdict["solved"]
        if right is None:
            right = judged[verdict["cell"]]["verdict"] == "solved" if verdict["cell"] in judged else None
        cell = dict(cells[verdict["cell"]], right=right, attempts=verdict["attempts"])
        out.setdefault(verdict["language"], {}).setdefault(verdict["task"], []).append(cell)
    return out


def mean(cells: list, key: str) -> float:
    return sum(c[key] for c in cells) / len(cells)


def ratio(a: dict, b: dict, key="generated") -> str:
    logs = [math.log(mean(a[t], key) / mean(b[t], key)) for t in a if t in b]
    n = len(logs)
    mu = sum(logs) / n
    if n < 2:
        return f"{math.exp(mu):.2f}"
    half = T95[n - 1] * math.sqrt(sum((x - mu) ** 2 for x in logs) / (n - 1) / n)
    return f"{math.exp(mu):.2f} ({math.exp(mu - half):.2f} to {math.exp(mu + half):.2f})"


def table(run: dict, base: dict, lent=()) -> str:
    pythons = {name: arm for other in [*lent, run] for name, arm in other.items() if name.startswith("python@")}
    every = {f"{name} (base)": arm for name, arm in base.items()} | run
    rows = ["| Arm | Right | With a correction | Without thinking | Generated per cell | of it thinking | Seconds | Over its base | Over Python, same variant |",
            "|---|---:|---:|---:|---:|---:|---:|---|---|"]
    for name, arm in every.items():
        cells = [c for task in arm.values() for c in task]
        language, _, variant = name.removesuffix(" (base)").partition("@")
        is_base = name.endswith("(base)")
        python = base.get("python") if is_base else next((pythons[f"python@{v}"] for v in [variant, *variant.split("+")] if f"python@{v}" in pythons), base.get("python"))
        right = "not judged" if any(c["right"] is None for c in cells) else f"{sum(c['right'] for c in cells)} of {len(cells)}"
        rows.append(f"| {name} | {right} | {sum(c['attempts'] > 1 for c in cells)} | {sum(c['silent'] for c in cells)} of {len(cells)} | "
                    f"{mean(cells, 'generated'):,.0f} | {mean(cells, 'thinking'):,.0f} | {mean(cells, 'seconds'):.0f} | "
                    f"{'–' if is_base else ratio(arm, base[language])} | {'–' if language == 'python' else ratio(arm, python)} |")
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("run", type=Path)
    parser.add_argument("--base", type=Path, required=True, nargs="+", help="the first is the base; the rest only lend their Python arms")
    args = parser.parse_args()
    print(table(read(args.run), read(args.base[0]), [read(more) for more in args.base[1:]]))


if __name__ == "__main__":
    main()
