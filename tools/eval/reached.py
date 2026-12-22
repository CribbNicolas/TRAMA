"""What the TRAMA answers of a run did (T-010): where they broke, and the names they reached for.

Usage:  python3 tools/eval/reached.py RUN_DIR        prints the part of SUMMARY.md about TRAMA

It reads the raw answers in calls.jsonl, takes the code of each as the loop did, and asks the parser
and the pass over names (`target/release/trama`) again, so the tables come from the committed files.
summarise.py puts the same text in SUMMARY.md. The answers of a held-back set are not read: only its
counts are given.

A name reached for is one the answer calls, or uses as a constructor, that is neither in the prelude
nor defined in the answer. A name is counted once per answer. Read the top of that table by hand
before acting on it: `x.name(...)` counts too, and may be a field.
"""

import json
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cell  # noqa: E402
import trama  # noqa: E402

RETURN = re.compile(r"\)\s*(->[^={]*)")
ERROR = re.compile(r"^error (\S+) (\d+):(\d+) (.*)")


def attempts_of(calls: list) -> list:
    """One entry per TRAMA answer: its cell, attempt, tokens, code, the parser's error and the unknown names."""
    out = []
    for call in calls:
        task, language, sample = call["cell"].split("/")
        if language != "trama":
            continue
        code = cell.extract_code(call["raw"].get("result", ""))
        said = trama.errors(code) if code is not None else "no code block"
        out.append({"task": task, "sample": int(sample), "attempt": call["attempt"], "output": call["usage"]["output"],
                    "code": code, "error": said, "unknown": trama.unknown_names(code) if code is not None and not said else {}})
    return out


def _table(rows: dict, head: str) -> list:
    """`rows` maps a key to the attempts it appears in, each with one line that shows it."""
    order = sorted(rows.items(), key=lambda kv: (-len({a["task"] for a, _ in kv[1]}), -len(kv[1]), kv[0]))
    lines = [f"| {head} | Tasks | Answers | Seen as |", "|---|---:|---:|---|"]
    for key, seen in order:
        shown = seen[0][1].strip().replace("|", "\\|")[:90]
        lines.append(f"| {key.replace('|', chr(92) + '|')} | {len({a['task'] for a, _ in seen})} | {len(seen)} | `` {shown} `` |")
    return lines


def section(calls: list, held_back: bool, ratio, paired) -> list:
    """The lines about TRAMA. `ratio` and `paired` are summarise.py's."""
    answers = attempts_of(calls)
    first = [a for a in answers if a["attempt"] == 1]
    clean = [a for a in first if not a["error"] and not a["unknown"]]
    lines = ["## TRAMA: judged by the parser alone", "",
             "Nothing executes TRAMA: an answer that parses may still be wrong, and none is called solved.", "",
             f"- First attempts that parse: {sum(not a['error'] for a in first)} of {len(first)}"
             + "".join(f"; sample {s}: {sum(not a['error'] for a in first if a['sample'] == s)} of {sum(a['sample'] == s for a in first)}"
                       for s in sorted({a["sample"] for a in first})) + ".",
             f"- First attempts that parse and use no name that nothing defines: {len(clean)} of {len(first)}."]
    codes = [a["code"] for a in first if a["code"]]
    if codes:
        share = sum(len(m) for c in codes for m in RETURN.findall(c)) / sum(map(len, codes))
        lines.append(f"- Return types are {share:.1%} of the characters of the first programs; refused for lack of one (T1016): "
                     f"{sum('T1016' in a['error'] for a in answers)} answers.")
    inputs = {}
    for call in calls:
        task, language, sample = call["cell"].split("/")
        if call["attempt"] == 1:
            usage = call["usage"]
            inputs.setdefault((task, sample), {})[language] = usage["input"] + usage["cache_write"] + usage["cache_read"]
    extra = [v["trama"] - v["python"] for v in inputs.values() if "trama" in v and "python" in v]
    if extra:
        lines.append(f"- What the reference costs to carry: {statistics.fmean(extra):,.0f} more input tokens in a first call than Python's, mean.")
    lines += ["", "Tokens generated on the first attempt, the geometric mean over tasks of the per-task ratio:", "",
              "| Ratio | Answers counted | Tasks | Ratio | 95% interval | Reading |", "|---|---|---:|---:|---|---|"]
    generated = {}
    for call in calls:
        if call["attempt"] == 1:
            task, language, sample = call["cell"].split("/")
            generated.setdefault(language, {}).setdefault(task, {})[int(sample)] = call["usage"]["output"]
    good = {(a["task"], a["sample"]) for a in clean}
    for other in ("python", "rust"):
        if other not in generated:
            continue
        for label, keep in (("all", lambda t, s: True), ("parse, with no unknown name", lambda t, s: (t, s) in good)):
            mine = {t: [v for s, v in by.items() if keep(t, s)] for t, by in generated.get("trama", {}).items()}
            r = ratio(paired({t: statistics.fmean(v) if v else None for t, v in mine.items()},
                             {t: statistics.fmean(by.values()) for t, by in generated[other].items()}))
            if r["n"] < 2:
                lines.append(f"| TRAMA over {other.capitalize()} | {label} | {r['n']} | – | – | too few tasks |")
            else:
                lines.append(f"| TRAMA over {other.capitalize()} | {label} | {r['n']} | {r['ratio']:.2f} | {r['low']:.2f} to {r['high']:.2f} | {r['reading']} |")
    lines.append("")
    if held_back:
        return lines
    broke, reached = {}, {}
    for a in answers:
        if a["error"]:
            m = ERROR.match(a["error"])
            code_lines = (a["code"] or "").split("\n")
            at = code_lines[int(m[2]) - 1] if m and int(m[2]) <= len(code_lines) else ""
            broke.setdefault(f"{m[1]} {m[4]}" if m else a["error"].split("\n")[0], []).append((a, at))
        for name in a["unknown"]:
            at = next((x for x in a["code"].split("\n") if re.search(rf"\b{re.escape(name)}\b", x)), "")
            reached.setdefault(f"`{name}`", []).append((a, at))
    lines += ["### Where answers broke, every attempt", ""] + (_table(broke, "Error") if broke else ["No answer was rejected."])
    lines += ["", "### Names reached for, every attempt that parses", ""] + (_table(reached, "Name") if reached else ["None."]) + [""]
    return lines


def main(argv):
    if len(argv) != 2:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    import summarise
    run = Path(argv[1])
    held_back = json.loads((run / "run.json").read_text(encoding="utf-8"))["set"].endswith("held-back")
    print("\n".join(section(summarise.load(run / "calls.jsonl"), held_back, summarise.ratio, summarise.paired)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
