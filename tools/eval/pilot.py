#!/usr/bin/env python3
"""Pilot for the coarse tests: what a call costs through Claude Code, before anything is built.

It makes twelve calls and runs no code the model writes, so it needs no Docker:
  - 4 of calibration: one-line prompts that show what surrounds every call (the floor)
    and whether usage on a continued conversation is reported per call or as a running total;
  - 8 on two small tasks, in Python and in Rust: a first attempt, then one change asked for in
    the same conversation, which stands in for a correction.
From those it projects the first run of docs/tasks/T-009 (48 cells) against its ceiling.

The calls go through `claude -p` under the plan Claude Code is logged in with, from an empty
directory outside the repository, with no tools and the system text replaced.

Usage:  python3 tools/eval/pilot.py [--model opus] [--effort high] [--out DIR]
It is superseded by the runner of T-009. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time

SYSTEM = (
    "You write one {language} source file that solves the task. "
    "Answer with a single code block that holds the complete file, and nothing else."
)
FIRST = "{statement}\n\nSignature: {signature}\n\nExamples:\n{examples}\n\nWrite the complete {language} file."
CHANGE = "{change}\n\nSend the complete {language} file again."

TASKS = [
    {
        "id": "word_count",
        "statement": (
            "Count how many times each word occurs in a text. A word is a run of letters, digits "
            "or apostrophes; an apostrophe at the start or end of a word is not part of it. "
            "Words are compared without regard to case and reported in lower case."
        ),
        "signature": {
            "Python": "def word_count(text: str) -> dict[str, int]",
            "Rust": "pub fn word_count(text: &str) -> std::collections::HashMap<String, u64>",
        },
        "examples": [
            'word_count("one fish two fish") is {"one": 1, "fish": 2, "two": 1}',
            "word_count(\"Don't stop, 'DON'T'\") is {\"don't\": 2, \"stop\": 1}",
            'word_count("") is {}',
        ],
        "change": "Change: a word may also contain a hyphen between two letters, as in \"well-known\".",
    },
    {
        "id": "ledger",
        "statement": (
            "Apply a list of operations to a set of accounts and return the final balances. "
            "An operation is (\"open\", name), (\"deposit\", name, amount), (\"withdraw\", name, amount) "
            "or (\"transfer\", from, to, amount). Amounts are positive whole numbers. It fails on an "
            "account that does not exist, on opening an account twice, and on taking out more than "
            "an account holds; when it fails, nothing after the failing operation is applied."
        ),
        "signature": {
            "Python": "def run(operations: list[tuple]) -> dict[str, int]   # raises ValueError",
            "Rust": "pub fn run(operations: &[Op]) -> Result<std::collections::BTreeMap<String, u64>, String>"
                    "   // define the enum Op with the four variants",
        },
        "examples": [
            'open a; deposit a 10; withdraw a 4 gives {"a": 6}',
            'open a; open b; deposit a 5; transfer a b 5 gives {"a": 0, "b": 5}',
            "open a; withdraw a 1 fails",
        ],
        "change": "Change: add the operation (\"close\", name), which fails unless the balance is zero and removes the account.",
    },
]

CELLS_IN_RUN = 48        # docs/tasks/T-009: 12 tasks, 2 languages, 2 samples
CORRECTIONS_IN_RUN = 16  # one cell in three
CEILING = 300_000        # output tokens


def call(prompt: str, system: str, args, cwd: str, resume: str | None = None) -> dict:
    cmd = ["claude", "-p", "--output-format", "json", "--model", args.model, "--effort", args.effort,
           "--tools", "", "--strict-mcp-config", "--max-turns", "1", "--system-prompt", system]
    if resume:
        cmd += ["--resume", resume]
    started = time.time()
    done = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd, timeout=900)
    try:
        answer = json.loads(done.stdout)
    except json.JSONDecodeError:
        sys.exit(f"claude did not return JSON (exit {done.returncode}):\n{done.stdout[:500]}\n{done.stderr[:500]}")
    answer["_seconds"] = round(time.time() - started, 1)
    if answer.get("is_error") or done.returncode != 0:
        sys.exit(f"the call failed: {answer.get('result')!r}")
    return answer


def counts(answer: dict) -> dict:
    usage = answer.get("usage", {})
    return {
        "input": usage.get("input_tokens", 0) + usage.get("cache_creation_input_tokens", 0)
                 + usage.get("cache_read_input_tokens", 0),
        "output": usage.get("output_tokens", 0),
        "thinking": usage.get("output_tokens_details", {}).get("thinking_tokens", 0),
        "cost": answer.get("total_cost_usd", 0.0),
        "seconds": answer["_seconds"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--model", default="opus")
    parser.add_argument("--effort", default="high")
    parser.add_argument("--out", default=None, help="where the raw answers are kept (default: a temporary directory)")
    args = parser.parse_args()

    if os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is set: Claude Code would bill the API and not the plan. Unset it for this shell.")
    version = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()
    out = pathlib.Path(args.out or tempfile.mkdtemp(prefix="trama-pilot-out-")).resolve()
    out.mkdir(parents=True, exist_ok=True)
    cwd = tempfile.mkdtemp(prefix="trama-pilot-empty-")  # nothing of the repository is visible from here
    rows = []

    def record(label: str, answer: dict) -> dict:
        (out / f"{label}.json").write_text(json.dumps(answer, indent=1), encoding="utf-8")
        row = counts(answer) | {"label": label}
        rows.append(row)
        print(f"{label:28} input {row['input']:>7}  output {row['output']:>6}  thinking {row['thinking']:>6}"
              f"  {row['seconds']:>6}s", flush=True)
        return row

    print(f"{version} · model {args.model} · effort {args.effort}\nraw answers: {out}\n")
    line = "Reply with exactly these ten words: ok ok ok ok ok ok ok ok ok ok"
    plain = "You answer in plain text."
    first = call(line, plain, args, cwd)
    a1 = record("calibration-a1", first)
    a2 = record("calibration-a2-continued", call(line, plain, args, cwd, resume=first["session_id"]))
    b1 = record("calibration-b1", call(line, plain, args, cwd))
    record("calibration-b2", call(line, plain, args, cwd))

    firsts, changes = [], []
    for task in TASKS:
        for language in ("Python", "Rust"):
            system = SYSTEM.format(language=language)
            prompt = FIRST.format(statement=task["statement"], signature=task["signature"][language],
                                  examples="\n".join("- " + e for e in task["examples"]), language=language)
            one = call(prompt, system, args, cwd)
            r1 = record(f"{task['id']}-{language}-first", one)
            two = call(CHANGE.format(change=task["change"], language=language), system, args, cwd,
                       resume=one["session_id"])
            r2 = record(f"{task['id']}-{language}-change", two)
            firsts.append(r1)
            changes.append((r1, r2))

    ratio = a2["output"] / max(a1["output"], 1)
    running = ratio >= 1.8
    how = ("a RUNNING TOTAL of the conversation" if running else
           "PER CALL" if ratio <= 1.3 else "UNCLEAR (read the two calibration-a files)")

    def of_change(pair, key):
        return pair[1][key] - pair[0][key] if running else pair[1][key]

    mean = lambda values: sum(values) / len(values)
    out_first = mean([r["output"] for r in firsts])
    out_change = mean([of_change(p, "output") for p in changes])
    by_language = {language: mean([r["output"] for r in firsts if f"-{language}-" in r["label"]])
                   for language in ("Python", "Rust")}
    seconds = mean([r["seconds"] for r in rows[4:]])
    projected = CELLS_IN_RUN * out_first + CORRECTIONS_IN_RUN * out_change
    calls = CELLS_IN_RUN + CORRECTIONS_IN_RUN
    # The cost of a continued conversation is documented as its total, so the last call of each counts.
    cost_total = a2["cost"] + rows[2]["cost"] + rows[3]["cost"] + sum(p[1]["cost"] for p in changes)

    print(f"""
--- paste from here ---
{version} · model {args.model} · effort {args.effort}
usage on a continued conversation is reported as: {how}  (output {a1['output']} then {a2['output']})
floor (input of a one-line call): {a1['input']} and {b1['input']} tokens
output per first attempt: {out_first:.0f} tokens (Python {by_language['Python']:.0f}, Rust {by_language['Rust']:.0f})
output per change in the same conversation: {out_change:.0f} tokens
seconds per call: {seconds:.0f}
this pilot: {len(rows)} calls, {sum(r['output'] for r in firsts) + sum(of_change(p, 'output') for p in changes):.0f} output tokens on the tasks, client estimate ${cost_total:.2f}
projected first run of T-009: {calls} calls, {projected:,.0f} output tokens = {100 * projected / CEILING:.0f}% of the ceiling of {CEILING:,}; about {calls * seconds / 60:.0f} minutes
--- to here ---
Two tasks and one sample: read every figure as within a factor of two.
The plan's own meter is not in these numbers: look at it before and after the pilot.""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
