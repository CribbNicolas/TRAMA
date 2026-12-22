"""The TRAMA side of the coarse tests (T-010): what a model is shown, and the judge, which is the parser.

Nothing executes TRAMA, so an answer is never right or wrong here: it parses or it is rejected. The
Rust parser (`target/release/trama`, built by `cargo build --release`) reads the text; no code runs,
so no box is needed. The names an answer uses that nothing defines are counted by reached.py and are
not shown to the model.

A task that can fail gets one failure type in the file it starts from, the same for every task.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from tasklib import parse_type, records_of  # noqa: E402

BINARY = ROOT / "target" / "release" / "trama"
REFERENCE = ROOT / "docs" / "eval" / "reference" / "trama.md"
FAILURE = "type Failure = | Failed"
ESCAPES = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\t": "\\t", "\r": "\\r", "{": "\\{", "}": "\\}"}


def reference(path=REFERENCE) -> str:
    """The reference as the model gets it: without the comments that mark its generated region."""
    return re.sub(r"<!--.*?-->\n", "", path.read_text(encoding="utf-8"), flags=re.S)


def type_text(tree) -> str:
    kind = tree[0]
    if kind in ("int", "float", "bool", "str"):
        return kind.capitalize()
    if kind == "list":
        return f"[{type_text(tree[1])}]"
    if kind == "map":
        return f"Map[Str, {type_text(tree[2])}]"
    if kind == "option":
        return f"Option[{type_text(tree[1])}]"
    if kind == "tuple":
        return "(" + ", ".join(type_text(t) for t in tree[1]) + ")"
    return tree[1]


def string(text: str) -> str:
    return '"' + "".join(ESCAPES.get(c) or (c if c.isprintable() else f"\\u{{{ord(c):X}}}") for c in text) + '"'


def value_text(value, tree, records) -> str:
    kind = tree[0]
    if kind == "float":
        return repr(float(value))
    if kind == "int":
        return str(value)
    if kind == "bool":
        return "true" if value else "false"
    if kind == "str":
        return string(value)
    if kind == "list":
        return "[" + ", ".join(value_text(v, tree[1], records) for v in value) + "]"
    if kind == "map":
        return "[" + (", ".join(f"{string(k)}: {value_text(v, tree[2], records)}" for k, v in value.items()) or ":") + "]"
    if kind == "option":
        return "None" if value is None else f"Some({value_text(value, tree[1], records)})"
    if kind == "tuple":
        return "(" + ", ".join(value_text(v, t, records) for v, t in zip(value, tree[1])) + ")"
    return f"{tree[1]}(" + ", ".join(f"{n}: {value_text(value[n], t, records)}" for n, t in records[tree[1]]) + ")"


def header(function) -> str:
    lines = [f"type {name}(" + ", ".join(f"{f}: {type_text(t)}" for f, t in fields) + ")"
             for name, fields in records_of(function).items()]
    lines += [FAILURE] if function["fails"] else []
    params = ", ".join(f"{p['name']}: {type_text(parse_type(p['type']))}" for p in function["params"])
    lines += [""] if lines else []
    lines += [f"fn {function['name']}({params}) -> {type_text(parse_type(function['result']))} {{", "  unreachable()", "}"]
    return "\n".join(lines) + "\n"


def example_lines(task) -> str:
    function, records = task["function"], records_of(task["function"])
    params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
    result, lines = parse_type(function["result"]), []
    for case in task["examples"]:
        call = f"{function['name']}(" + ", ".join(value_text(case["input"][n], t, records) for n, t in params) + ")"
        outcome = "fails with `Failed`" if "fails" in case else f"returns `{value_text(case['expected'], result, records)}`"
        lines.append(f"- `{call}` {outcome}")
    return "\n".join(lines)


def errors(text: str) -> str:
    """What the parser says of a text, as `trama parse` prints it; empty when it parses."""
    if not BINARY.exists():
        raise SystemExit("target/release/trama is not built: run `cargo build --release`.")
    done = subprocess.run([str(BINARY), "parse", "-"], input=text, capture_output=True, text=True, encoding="utf-8")
    if done.returncode not in (0, 1):
        raise RuntimeError(f"trama parse failed: {done.stderr[:500]}")
    return "" if done.returncode == 0 else done.stdout.strip().replace(" - ", " ", 1)


def judge(text: str) -> dict:
    """The result cell.play reads, in the form of box.run: a text that parses has nothing more to run."""
    said = errors(text)
    return {"built": not said, "build_output": said, "cases": []}


def judge_running(text: str, task: dict, examples: int, typed=False, trial=None) -> dict:
    """The same with the evaluator of T-027 as the judge: the types, and the first `examples` cases.
    With `typed`, a `let` or a `var` may write its type, which is checked."""
    said = "" if typed else errors(text)
    if said:
        return {"built": False, "build_output": said, "cases": []}
    shown = dict(task, vectors=[], added=[], examples=task["examples"][:examples])
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "evaluator" / "judge.py"), "--answer"],
                          input=json.dumps({"source": text, "task": shown, "typed": typed}), capture_output=True, text=True, encoding="utf-8", timeout=300,
                          env=dict(os.environ, TRAMA_TRIAL=trial or ""))
    if done.returncode != 0:
        raise RuntimeError(f"the evaluator failed: {done.stderr[-500:]}")
    result = json.loads(done.stdout)
    if result["problem"]:
        return {"built": False, "build_output": result["problem"], "cases": [], "said": "The file is refused:"}
    return {"built": True, "build_output": "", "cases": [
        {"verdict": c["verdict"], "stderr": c["why"] or "" if c["verdict"] == "crashed" else "", "got": c["why"]} for c in result["cases"]]}


def unknown_names(text: str) -> dict:
    """{name: how many times it is called or used} of the names nothing defines, by `trama names --unknown`."""
    done = subprocess.run([str(BINARY), "names", "--unknown", "-"], input=text, capture_output=True, text=True, encoding="utf-8")
    return {name: int(count) for name, count in (line.rsplit(" ", 1) for line in done.stdout.split("\n") if line)}
