"""A provider that replays answers from a file, for the tests (T-009). It calls no model.

The script is JSON:
  {"version": "...", "version_after": {"calls": N, "version": "..."},   (optional: a change of version)
   "cells": {"<task>/<language>/<sample>": ["answer 1", "answer 2", ...],
             "calibration/<name>": [...]}}

The answers of a cell are given in order, one per attempt. Usage is made up and deterministic: the
input is a floor of 100 tokens plus a quarter of every character of the conversation so far, all of
it read from cache but the new part; the output is a quarter of the answer's characters.
"""
import json
import os

FLOOR = 100
_calls = 0


class ProviderError(Exception):
    pass


def _script():
    return json.loads(open(os.environ["TRAMA_SCRIPT"], encoding="utf-8").read())


def version() -> str:
    script = _script()
    change = script.get("version_after")
    if change and _calls >= change["calls"]:
        return change["version"]
    return script["version"]


def call(model, effort, system, prompt, state, usage_mode="per call"):
    global _calls
    script = _script()
    state = {"turn": 0, "seen": len(system) // 4 + FLOOR} | dict(state)
    key = state["cell"]
    answers = script["cells"].get(key)
    if answers is None or state["turn"] >= len(answers):
        raise ProviderError(f"the script has no answer {state['turn'] + 1} for {key!r}")
    text = answers[state["turn"]]
    _calls += 1
    new = len(prompt) // 4
    usage = {"input": new, "cache_write": 0, "cache_read": state["seen"], "output": len(text) // 4,
             "cost_usd": round((new + state["seen"]) * 1e-6 + len(text) // 4 * 1e-5, 6)}
    state.update(turn=state["turn"] + 1, seen=state["seen"] + new + len(text) // 4)
    raw = {"result": text, "usage": usage, "scripted": True}
    return {"text": text, "usage": usage, "model": "scripted", "seconds": 0.0, "raw": raw}, state


def make(root, which: str, languages: list, samples: int) -> dict:
    """The script the tests replay, made from the reference solutions of a set:
    sample 1 answers with the reference; every later sample first answers with no code, then with
    the reference broken in one line (check_tasks.broken), then with the reference."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import check_tasks  # noqa: E402

    fence = {"python": "python", "rust": "rust"}
    ext = {"python": "py", "rust": "rs"}
    cells = {"calibration/a": ["ok ok ok ok ok ok ok ok ok ok"] * 2, "calibration/b": ["ok ok ok ok ok ok ok ok ok ok"],
             "calibration/context": ["nothing"]}
    for path in sorted((Path(root) / "docs" / "eval" / "tasks" / which).glob("*.json")):
        task = json.loads(path.read_text(encoding="utf-8"))
        for language in languages:
            reference = (Path(root) / "docs" / "eval" / "tasks" / "solutions" / f"{path.stem}.{ext[language]}").read_text(encoding="utf-8")
            good = f"```{fence[language]}\n{reference}```"
            bad = f"```{fence[language]}\n{check_tasks.broken(reference, language, task['function'])}```"
            for sample in range(1, samples + 1):
                cells[f"{path.stem}/{language}/{sample}"] = [good] if sample == 1 else ["I cannot run code here.", bad, good]
    return {"version": "scripted 1", "cells": cells}


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 4:
        sys.exit("usage: python3 tools/eval/providers/scripted.py ROOT SET OUT_FILE")
    script = make(sys.argv[1], sys.argv[2], ["python", "rust"], 2)
    open(sys.argv[3], "w", encoding="utf-8").write(json.dumps(script, ensure_ascii=False, indent=1) + "\n")
