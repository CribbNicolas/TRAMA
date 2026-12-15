#!/usr/bin/env python3
"""How many tasks each agent configuration resolved, in the collection T-007 draws from.

It asks the Hugging Face datasets server for counts only: no trajectory is downloaded.
For each configuration it prints the runs and the resolved runs; then, per task, how many
tasks were resolved at least once by each configuration and by all of them.

Usage:  python3 tools/studies/reading/tasks_resolved.py CONFIG [CONFIG ...] [--json FILE]
Example: python3 tools/studies/reading/tasks_resolved.py \
             claude-code-cli/claude-opus-4-8/effort-high swelike-py/claude-opus-4-8-tools-2026
Network: yes (datasets-server.huggingface.co). Standard library only. It takes some minutes:
one request per task and configuration, two at a time, retried when the server is slow.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import time
import urllib.parse
import urllib.request

SERVER = "https://datasets-server.huggingface.co"
DATASET = "nebius/SWE-rebench-leaderboard-trajectories"
SUBSET = "python_spring2026"


def get(path: str, **params) -> dict:
    url = f"{SERVER}/{path}?" + urllib.parse.urlencode({"dataset": DATASET, **params})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=120) as answer:
                return json.load(answer)
        except OSError:
            if attempt == 5:
                raise
            time.sleep(3 * (attempt + 1))
    raise AssertionError("unreachable")


def count(where: str) -> int:
    return get("filter", config=SUBSET, split="train", where=where, offset=0, length=0)["num_rows_total"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("configs", nargs="+", help="values of agent_config_id")
    parser.add_argument("--json", help="write the per-task counts to this file")
    args = parser.parse_args()

    statistics = get("statistics", config=SUBSET, split="train")["statistics"]
    tasks = sorted(next(c for c in statistics if c["column_name"] == "instance_id")
                   ["column_statistics"]["frequencies"])
    print(f"{DATASET}, {SUBSET}: {len(tasks)} tasks")
    for config in args.configs:
        runs = count(f"\"agent_config_id\"='{config}'")
        resolved = count(f"\"agent_config_id\"='{config}' AND \"resolved\"=1")
        print(f"{config}: {resolved} of {runs} runs resolved", flush=True)

    def per_task(pair):
        config, task = pair
        return config, task, count(f"\"agent_config_id\"='{config}' AND \"instance_id\"='{task}' AND \"resolved\"=1")

    table: dict[str, dict[str, int]] = {config: {} for config in args.configs}
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        for config, task, n in pool.map(per_task, [(c, t) for c in args.configs for t in tasks]):
            table[config][task] = n
    solved = {config: {t for t, n in table[config].items() if n} for config in args.configs}
    for config in args.configs:
        print(f"{config}: {len(solved[config])} of {len(tasks)} tasks resolved at least once")
    print(f"resolved by all: {len(set.intersection(*solved.values()))}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as out:
            json.dump(table, out, indent=1, sort_keys=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
