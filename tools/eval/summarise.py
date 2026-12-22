#!/usr/bin/env python3
"""Summarise a run of the coarse tests (T-009): SUMMARY.md from a run directory.

Usage:
  python3 tools/eval/summarise.py RUN_DIR            writes RUN_DIR/SUMMARY.md and prints it
  python3 tools/eval/summarise.py --simulate RATIO [--tasks N] [--samples N] [--runs N] [--seed N]

Per language, the five measures: attempts to pass the examples, what a correction adds to the
context, tokens generated, solved, and cost. Then the ratio of Rust to Python per measure: the
geometric mean over tasks of the per-task ratio, with its 95% interval (Student's t on the per-task
log ratios), whether that interval resolves a quarter, and how many tasks the spread asks for
(T-009, "Reading the result"): the fewest tasks whose interval, at that spread, would be no wider
than a quarter, about (2 sd / ln 1.25) squared. Then the ratio between the samples of one language, as the run's own
noise; the floor at the start and the end; the pilot's projection against what the run took.
A run with TRAMA gets the part reached.py writes, judged by the parser alone (T-010).
For the held-back set, totals only, and the SHA-256 of every raw file of the run directory, which
stays outside the repository: the summary is what goes into it.

--simulate runs the same analysis on simulated cells with a known ratio, and prints the range of the
ratio it observes. The model of a cell is round 13's (research/claude/round-13.md): the per-task
spread of the log ratio is 0.41, the spread between samples 0.09, a first attempt costs 1,000
output tokens, and one cell in three needs a correction that costs 1,450.
"""
import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path

QUARTER = math.log(1.25)
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093,
        20: 2.086, 21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060, 26: 2.056, 27: 2.052, 28: 2.048,
        29: 2.045, 30: 2.042, 31: 2.040, 32: 2.037, 33: 2.035, 34: 2.032, 35: 2.030, 36: 2.028, 37: 2.026,
        38: 2.024, 39: 2.023, 40: 2.021, 45: 2.014, 50: 2.009, 60: 2.000, 80: 1.990, 100: 1.984, 120: 1.980,
        1000: 1.962}
MEASURES = [("attempts", "Attempts to pass the examples"), ("correction", "What a correction adds (input tokens)"),
            ("generated", "Tokens generated per cell"), ("cost", "Cost per cell, Claude Code's estimate (USD)")]


def t975(df: int) -> float:
    """Student's t at 97.5%. Between two rows of the table, the row below is taken: the larger t."""
    return T975[max(k for k in T975 if k <= df)] if df < 1000 else 1.960


def load(path: Path) -> list:
    if not path.exists():
        return []
    # Not splitlines(): it also breaks at U+2028, U+2029 and U+0085, which a JSON string may hold unescaped.
    return [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line.strip()]


def total_input(usage: dict) -> int:
    return usage["input"] + usage["cache_write"] + usage["cache_read"]


def cell_measures(calls: list, verdict: dict) -> dict:
    calls = sorted(calls, key=lambda c: c["attempt"])
    adds = [total_input(b["usage"]) - total_input(a["usage"]) for a, b in zip(calls, calls[1:])]
    return {"attempts": verdict["attempts"], "correction": statistics.fmean(adds) if adds else None,
            "generated": sum(c["usage"]["output"] for c in calls), "cost": sum(c["usage"]["cost_usd"] for c in calls),
            "solved": bool(verdict["solved"]), "corrections": adds}


def tasks_needed(sd: float) -> int:
    """The fewest tasks whose interval, at this spread of per-task log ratios, is no wider than a
    quarter either side. It is about (2 sd / ln 1.25) squared, with the same t as the interval, so
    that a run that does not resolve a quarter never asks for fewer tasks than it has."""
    m = 2
    while t975(m - 1) * sd / math.sqrt(m) > QUARTER and m < 10_000:
        m += 1
    return m


def ratio(per_task: dict) -> dict:
    """The geometric mean over tasks of the per-task ratio, with its interval and reading.
    `per_task` maps a task to (rust value, python value); tasks without both are left out."""
    logs = [math.log(r / p) for r, p in per_task.values() if r and p]
    n = len(logs)
    if n == 0:
        return {"n": 0}
    mean = statistics.fmean(logs)
    if n < 2:
        return {"n": n, "ratio": math.exp(mean)}
    sd = statistics.stdev(logs)
    half = t975(n - 1) * sd / math.sqrt(n)
    low, high = math.exp(mean - half), math.exp(mean + half)
    resolves = half <= QUARTER
    needed = tasks_needed(sd)
    if (high < 1 or low > 1) and (math.exp(mean) > 1.25 or math.exp(mean) < 0.8):
        reading = "a difference above a quarter, with the interval on one side of 1"
    elif not resolves:
        reading = f"this size does not resolve a quarter; the spread asks for about {needed} tasks"
    elif low >= 0.8 and high <= 1.25:
        reading = "no difference above a quarter: the interval lies within a quarter of 1"
    else:
        reading = "neither: the interval reaches past a quarter, and does not lie on one side of 1"
    return {"n": n, "ratio": math.exp(mean), "low": low, "high": high, "sd": sd, "resolves": resolves,
            "needed": needed, "reading": reading}


def per_task_means(cells: list, measure: str, language: str, sample=None) -> dict:
    out = {}
    for task in sorted({c["task"] for c in cells}):
        values = [c[measure] for c in cells if c["task"] == task and c["language"] == language
                  and (sample is None or c["sample"] == sample) and c[measure] is not None]
        out[task] = statistics.fmean(values) if values else None
    return out


def paired(a: dict, b: dict) -> dict:
    return {t: (a[t], b.get(t)) for t in a if a[t] is not None and b.get(t) is not None}


def fmt(x, digits=2) -> str:
    return "–" if x is None else f"{x:,.{digits}f}"


def summary(run: Path) -> str:
    settings = json.loads((run / "run.json").read_text(encoding="utf-8"))
    verdicts = load(run / "verdicts.jsonl")
    calls = load(run / "calls.jsonl")
    discarded = load(run / "discarded.jsonl")
    protocol = json.loads((run / "protocol.json").read_text(encoding="utf-8"))
    cells = []
    for v in verdicts:
        m = cell_measures([c for c in calls if c["cell"] == v["cell"]], v)
        cells.append(m | {"task": v["task"], "language": v["language"], "sample": v["sample"],
                          "no_code": v["no_code"], "added": v.get("added"),
                          "passed": v.get("passed_examples", True)})
    languages = [lang for lang in ("python", "rust", "trama") if any(c["language"] == lang for c in cells)]
    held_back = settings["set"].endswith("held-back")
    spent = sum(c["usage"]["output"] for c in calls + discarded)
    ceiling = protocol["run"]["ceiling_output_tokens"]
    lines = [f"# Summary of run `{run.name}`", "",
             f"- Set: {settings['set']}; languages: {', '.join(settings['languages'])}; samples: {settings['samples']}.",
             f"- Called: {', '.join(settings['versions'])} ({settings['provider']}); model {settings['model']} at effort "
             f"{settings['effort']}; models reported: {', '.join(sorted({c['model'] for c in calls})) or '–'}.",
             f"- Cells: {len(verdicts)} done, {len({c['cell'] for c in discarded})} thrown away; "
             f"calls: {len(calls)} kept, {len(discarded)} thrown away, of which {sum('failed' in c for c in discarded)} "
             f"failed ({sum('failed' in c and not c['usage_known'] for c in discarded)} with no usage known).",
             f"- Output tokens: {spent:,} of the ceiling of {ceiling:,}.", ""]

    lines += ["## Per language", "", "| Measure | " + " | ".join(languages) + " |", "|---|" + "---:|" * len(languages)]
    for key, label in MEASURES:
        row = []
        for lang in languages:
            if key == "correction":
                values = [a for c in cells if c["language"] == lang for a in c["corrections"]]
            else:
                values = [c[key] for c in cells if c["language"] == lang]
            row.append(fmt(statistics.fmean(values) if values else None, 4 if key == "cost" else 2))
        lines.append(f"| {label}, mean | " + " | ".join(row) + " |")
    for lang_row, label in ((lambda lang: [c for c in cells if c["language"] == lang], "Solved"),):
        lines.append(f"| {label} | " + " | ".join(
            "not judged" if lang == "trama" else f"{sum(c['solved'] for c in lang_row(lang))} of {len(lang_row(lang))}"
            for lang in languages) + " |")
    lines.append("| Cells with at least one correction | " + " | ".join(
        f"{sum(c['attempts'] > 1 for c in lang_row(lang))} of {len(lang_row(lang))}" for lang in languages) + " |")
    lines.append("| Cells that never passed the examples, whose attempts are the limit | " + " | ".join(
        str(sum(not c["passed"] for c in lang_row(lang))) for lang in languages) + " |")
    lines.append("| Answers with no code | " + " | ".join(
        str(sum(c["no_code"] for c in cells if c["language"] == lang)) for lang in languages) + " |")
    added = {lang: [c["added"] for c in cells if c["language"] == lang and c["added"]] for lang in languages}
    if any(added.values()):
        lines.append("| Added vectors passed, apart from the verdict | " + " | ".join(
            f"{sum(a[0] for a in added[lang])} of {sum(a[1] for a in added[lang])}" for lang in languages) + " |")
    lines.append("")

    if "trama" in languages:
        import reached
        lines += reached.section(calls, held_back, ratio, paired)

    if held_back:
        lines += ["The held-back set is reported as totals only.", "",
                  "## Raw files", "",
                  "The run directory of the held-back set stays outside the repository, on the machine that ran it "
                  "and in a copy, since it holds the model's answers to those tasks. This summary goes into the "
                  "repository; the SHA-256 of each raw file lets the numbers above be checked against them.", "",
                  "| File | Bytes | SHA-256 |", "|---|---:|---|"]
        for path in sorted(p for p in run.iterdir() if p.is_file() and p.name != "SUMMARY.md"):
            data = path.read_bytes()
            lines.append(f"| {path.name} | {len(data):,} | `{hashlib.sha256(data).hexdigest()}` |")
        lines.append("")
    elif languages[:2] == ["python", "rust"]:
        lines += ["## Rust over Python", "",
                  "The geometric mean over tasks of the per-task ratio, with its 95% interval (Student's t on the "
                  "per-task log ratios). A difference above a quarter is acted on only when the interval lies on "
                  "one side of 1 (T-009, \"Reading the result\").", "",
                  "| Measure | Tasks | Ratio | 95% interval | Reading |", "|---|---:|---:|---|---|"]
        for key, label in MEASURES:
            r = ratio(paired(per_task_means(cells, key, "rust"), per_task_means(cells, key, "python")))
            if r["n"] < 2:
                lines.append(f"| {label} | {r['n']} | {fmt(r.get('ratio'))} | – | too few tasks |")
            else:
                lines.append(f"| {label} | {r['n']} | {fmt(r['ratio'])} | {fmt(r['low'])} to {fmt(r['high'])} | {r['reading']} |")
        rates = {lang: sum(c["solved"] for c in cells if c["language"] == lang) / max(1, sum(c["language"] == lang for c in cells))
                 for lang in ("python", "rust")}
        lines += [f"| Solved, share of cells | – | – | – | Python {rates['python']:.2f}, Rust {rates['rust']:.2f} |", ""]

        lines += ["## The run's own noise: sample 1 over sample 2", "",
                  "Reported as a description; it decides nothing (T-009, \"The controls\").", "",
                  "| Language | Measure | Tasks | Ratio |", "|---|---|---:|---:|"]
        for lang in languages:
            for key in ("generated", "attempts"):
                r = ratio(paired(per_task_means(cells, key, lang, 1), per_task_means(cells, key, lang, 2)))
                lines.append(f"| {lang} | {key} | {r['n']} | {fmt(r.get('ratio'))} |")
        lines.append("")

        lines += ["## Per task", "", "| Task | " + " | ".join(f"{lang}: solved, tokens generated" for lang in languages) + " |",
                  "|---|" + "---|" * len(languages)]
        for task in sorted({c["task"] for c in cells}):
            row = []
            for lang in languages:
                mine = [c for c in cells if c["task"] == task and c["language"] == lang]
                row.append(("not judged" if lang == "trama" else f"{sum(c['solved'] for c in mine)} of {len(mine)}") + f", {fmt(statistics.fmean([c['generated'] for c in mine]) if mine else None, 0)}")
            lines.append(f"| {task} | " + " | ".join(row) + " |")
        lines.append("")

    lines += ["## Floor and pilot", ""]
    names = ["calibration.json"] + sorted(p.name for p in run.glob("calibration-*.json") if p.name != "calibration-end.json")
    for name in names + ["calibration-end.json"]:
        path = run / name
        if path.exists():
            cal = json.loads(path.read_text(encoding="utf-8"))
            lines.append(f"- {name}: {cal['version']}; usage {cal['usage_mode']}, cost {cal['cost_mode']}; "
                         f"floor {cal['floor']} then {cal['floor_again']}; "
                         f"context check {'markers ' + ', '.join(cal['context_markers_found']) if cal['context_markers_found'] else 'clean'}.")
        else:
            lines.append(f"- {name}: not taken.")
    start, end = run / "calibration.json", run / "calibration-end.json"
    if start.exists() and end.exists():
        a, b = (json.loads(p.read_text(encoding="utf-8"))["floor"] for p in (start, end))
        lines.append(f"- The floor is flat: {'yes' if a == b else f'no, it moved from {a} to {b}'}.")
    pilot_path = run / "pilot.json"
    if pilot_path.exists():
        pilot = json.loads(pilot_path.read_text(encoding="utf-8"))
        lines.append(f"- Pilot: projected {pilot['projected_output_tokens']:,} output tokens for {pilot['cells']} cells; "
                     f"the run took {spent:,} for {len(verdicts)}.")
    return "\n".join(lines) + "\n"


def simulate(true_ratio: float, tasks: int, samples: int, runs: int, seed: int) -> dict:
    """Simulated runs of tokens generated, analysed by `ratio` as a real run is."""
    rng = random.Random(seed)
    tau, s_len, first, correction, p = 0.41, 0.09, 1000.0, 1450.0, 1 / 3
    observed, resolved, needed = [], 0, []
    for _ in range(runs):
        per_task = {}
        for t in range(tasks):
            size, gap = rng.gauss(0, 0.5), rng.gauss(0, tau)
            means = []
            for log_ratio in (math.log(true_ratio) + gap, 0.0):
                values = []
                for _ in range(samples):
                    base = first * math.exp(size + log_ratio + rng.gauss(0, s_len))
                    values.append(base + (correction * base / first if rng.random() < p else 0.0))
                means.append(statistics.fmean(values))
            per_task[t] = (means[0], means[1])
        r = ratio(per_task)
        observed.append(r["ratio"])
        resolved += r["resolves"]
        needed.append(r["needed"])
    observed.sort()
    return {"low": observed[int(0.025 * runs)], "high": observed[int(0.975 * runs) - 1],
            "resolves": resolved / runs, "needed": statistics.median(needed)}


def main(argv):
    args = argv[1:]
    if args and args[0] == "--simulate":
        options = dict(zip(args[2::2], args[3::2]))
        tasks, samples = int(options.get("--tasks", 11)), int(options.get("--samples", 2))
        runs, seed = int(options.get("--runs", 20000)), int(options.get("--seed", 1))
        s = simulate(float(args[1]), tasks, samples, runs, seed)
        print(f"true ratio {float(args[1])}, {tasks} tasks, {samples} samples, two languages ({tasks * samples * 2} cells), "
              f"{runs:,} simulated runs:\n  observed ratio, 95% of runs: {s['low']:.2f} to {s['high']:.2f}\n"
              f"  runs whose interval resolves a quarter: {100 * s['resolves']:.0f}%\n"
              f"  tasks the spread asks for, median: {s['needed']:.0f}")
        return 0
    if len(args) != 1:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    run = Path(args[0])
    text = summary(run)
    (run / "SUMMARY.md").write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
