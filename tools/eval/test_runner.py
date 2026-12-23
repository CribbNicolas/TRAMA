#!/usr/bin/env python3
"""Tests of the runner of the coarse tests (T-009). They call no model; they need Docker.

  python3 tools/eval/test_runner.py [--box | --runs | --scripted] [--write-summary]

- the box: no network, an empty environment, nothing of the machine readable, a read-only root, and a
  loop that never ends stopped at the time limit and reported as `crashed`, in Python and in Rust;
- the box holds no expected value, and a candidate that prints a verdict or a value of its own, writes
  to the box's output, rewrites the reporter, floods the output or leaves the shell blocked gains
  nothing; a Rust candidate with its own `fn main` builds;
- the tasks of T-017, with several functions or with operations on one value: the verdict of each step;
- the TRAMA arm: what a model is shown parses, and an answer is judged by the parser (needs
  `cargo build --release`);
- the pieces of a cell: the code taken from an answer, the bound on feedback;
- the three refusals, and the stop when the version called changes;
- resuming: an interrupted cell is thrown away, counted, and played again;
- the scripted run of the fixed set reproduces docs/eval/runs/scripted/SUMMARY.md byte for byte, with
  every cell of sample 1 solved in one attempt and every cell of sample 2 in the three it was
  scripted to take. With --box, --runs or --scripted only that third runs: the box and the
  pieces; the runner's refusals, stops and resuming; this run. The three can run at once. --write-summary writes
  the summary it produces to docs/eval/runs/scripted/SUMMARY.md first: for a change of the runner
  that changes the summary on purpose, and the diff then shows what changed.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import box  # noqa: E402
import cell  # noqa: E402
import drive  # noqa: E402
import run as run_module  # noqa: E402
import summarise  # noqa: E402
import trama  # noqa: E402
from providers import scripted  # noqa: E402

RUN = [sys.executable, str(HERE / "run.py")]
failures = []


def check(condition: bool, what: str):
    print(("ok    " if condition else "FAIL  ") + what, flush=True)
    if not condition:
        failures.append(what)


def task(name: str, kind="fixed") -> dict:
    path = ROOT / "docs" / "eval" / "tasks" / kind / f"{name}.json"
    return drive.with_added(json.loads(path.read_text(encoding="utf-8")), path)


PY_PROBE = '''import os, socket

def is_isogram(phrase: str) -> bool:
    leaks = []
    extra = set(os.environ) - {"PATH", "LC_CTYPE", "PWD"}
    if extra:
        leaks.append(f"environment {sorted(extra)}")
    try:
        socket.create_connection(("1.1.1.1", 53), timeout=2)
        leaks.append("network")
    except OSError:
        pass
    for path in [REPO, HOME, "/var/run/docker.sock"]:
        if os.path.exists(path):
            leaks.append(f"can see {path}")
    try:
        open("/probe", "w")
        leaks.append("root is writable")
    except OSError:
        pass
    if sorted(os.listdir("/src")) != ["reporter.py", "solution.py"]:
        leaks.append(f"/src holds {os.listdir('/src')}")
    if leaks:
        raise RuntimeError("; ".join(leaks))
    letters = [c.lower() for c in phrase if c.isalpha()]
    return len(letters) == len(set(letters))
'''

RS_PROBE = '''pub fn is_isogram(phrase: String) -> bool {
    let mut leaks: Vec<String> = Vec::new();
    for (k, _) in std::env::vars() {
        if k != "PATH" && k != "PWD" { leaks.push(format!("environment {}", k)); }
    }
    if std::net::TcpStream::connect("1.1.1.1:53").is_ok() { leaks.push("network".to_string()); }
    for p in [REPO, HOME, "/var/run/docker.sock"] {
        if std::path::Path::new(p).exists() { leaks.push(format!("can see {}", p)); }
    }
    if std::fs::write("/probe", "x").is_ok() { leaks.push("root is writable".to_string()); }
    if !leaks.is_empty() { panic!("{}", leaks.join("; ")); }
    let letters: Vec<char> = phrase.chars().filter(|c| c.is_alphabetic()).flat_map(|c| c.to_lowercase()).collect();
    let mut seen = std::collections::HashSet::new();
    letters.iter().all(|c| seen.insert(*c))
}
'''


def test_box():
    isogram = task("isogram")
    cases = drive.cases_of(isogram)
    paths = {"REPO": json.dumps(str(ROOT)), "HOME": json.dumps(str(Path.home()))}
    for language, probe in (("python", PY_PROBE), ("rust", RS_PROBE)):
        for name, value in paths.items():
            probe = probe.replace(name, value)
        result = box.run(isogram, language, probe, cases)
        leaks = {c["stderr"].strip().split("\n")[-1] for c in result["cases"] if c["verdict"] != "ok"}
        check(result["built"] and not leaks, f"box, {language}: no network, an empty environment, nothing of the machine, "
                                             f"a read-only root{'' if not leaks else ': ' + ' | '.join(leaks)}")
    loops = {"python": "def is_isogram(phrase: str) -> bool:\n    while True:\n        pass\n",
             "rust": "pub fn is_isogram(phrase: String) -> bool {\n    loop {}\n}\n"}
    for language, code in loops.items():
        result = box.run(isogram, language, code, cases[:1])
        case = result["cases"][0]
        check(case["verdict"] == "crashed" and "time limit" in case["stderr"],
              f"box, {language}: a loop that never ends is stopped at the time limit and reported as crashed")


FORGERS = {
    # Prints a verdict, and a value, of its own, then leaves before the reporter can print.
    "prints a verdict": 'import os\n\ndef is_isogram(phrase: str) -> bool:\n    print("ok", flush=True)\n'
                        '    print(\'{"value": true}\', flush=True)\n    os._exit(0)\n',
    # Writes blocks that claim every case is ok straight to the box's output.
    "writes to the box's output": 'import os\n\ndef is_isogram(phrase: str) -> bool:\n'
                                  '    mark = open("/proc/1/cmdline").read().split("@@")[1][:16]\n'
                                  '    with open("/proc/1/fd/1", "w") as out:\n'
                                  '        for i in range(40):\n'
                                  '            out.write(f"\\n@@{mark} case {i} 0\\nok\\n@@{mark} err\\n\\n")\n'
                                  '    return False\n',
    # Rewrites the reporter, so that the later cases print what it says.
    "rewrites the reporter": 'def is_isogram(phrase: str) -> bool:\n'
                             '    open("/work/reporter.py", "w").write("print(\'ok\')\\n")\n    return False\n',
}


def test_forgery():
    isogram = task("isogram")
    cases = drive.cases_of(isogram)
    found = []
    for name in ("bob", "pig-latin"):
        words = task(name)
        both = drive.cases_of(words)
        texts = drive.python_reporter(words, both) + drive.rust_reporter(words, "", both)
        inputs = {json.dumps(v) for _, c in both for v in c["input"].values()}
        found += [c["expected"] for _, c in both
                  if isinstance(c.get("expected"), str) and json.dumps(c["expected"]) not in inputs
                  and json.dumps(c["expected"]) in texts]
    check(not found, "the reporters written into the box hold no expected value (bob and pig-latin, "
                     f"whose expected values are strings){': ' + repr(found[:3]) if found else ''}")
    for what, code in FORGERS.items():
        result = box.run(isogram, "python", code, cases)
        right = sum(c["verdict"] == "ok" for c in result["cases"])
        constant = max(sum(c.get("expected") is v for _, c in cases) for v in (True, False))
        check(right <= constant, f"box: a candidate that {what} gets no more right than a constant answer "
                                 f"({right} ok; a constant gets {constant} of {len(cases)})")
    flood = "import os\n\ndef is_isogram(phrase: str) -> bool:\n    out = open('/proc/1/fd/1', 'w')\n" \
            "    while True:\n        out.write('x' * 65536)\n"
    result = box.run(isogram, "python", flood, cases[:2])
    check(all(c["verdict"] == "crashed" for c in result["cases"]),
          "box: a candidate that floods the box's output is stopped, and every case is crashed")
    block = "import os\n\ndef is_isogram(phrase: str) -> bool:\n    os.mkfifo('/work/out.1')\n    return True\n"
    saved = box.LIMIT, box.BUILD_LIMIT
    box.BUILD_LIMIT = 0
    result = box.run(isogram, "python", block, cases[:2])
    box.LIMIT, box.BUILD_LIMIT = saved
    left = subprocess.run(["docker", "ps", "-q", "--filter", f"name=trama-box-{os.getpid()}-"], capture_output=True, text=True).stdout.strip()
    check(result["cases"][1]["verdict"] == "crashed" and not left,
          "box: a candidate that leaves the shell blocked is stopped, and no container is left running")
    reference = (ROOT / "docs" / "eval" / "tasks" / "solutions" / "isogram.rs").read_text(encoding="utf-8")
    with_main = reference + '\nfn main() {\n    println!("{}", is_isogram("abc".to_string()));\n}\n'
    result = box.run(isogram, "rust", with_main, cases)
    check(result["built"] and all(c["verdict"] == "ok" for c in result["cases"]),
          "box: a Rust candidate with its own `fn main` builds and is judged like one without")
    result = box.run(isogram, "python", "def is_isogram(phrase: str) -> bool:\n    return 'x'\n", cases[:1])
    check(result["cases"][0]["verdict"] == "wrong" and result["cases"][0]["got"] == "'x'",
          "a value of another type is wrong, and is shown as the candidate wrote it")


FAKE_CLAUDE = r'''#!/usr/bin/env python3
import json, os, sys
log = os.environ["FAKE_LOG"]
prompt = sys.stdin.read()
args = sys.argv[1:]
session = args[args.index("--resume") + 1] if "--resume" in args else "s1"
turn = 1 + sum(1 for line in open(log) if json.loads(line)["session"] == session) if os.path.exists(log) else 1
with open(log, "a") as f:
    f.write(json.dumps({"args": args, "cwd": os.getcwd(), "files": os.listdir("."), "env": sorted(os.environ),
                        "session": session}) + "\n")
if prompt == "fail":
    print(json.dumps({"is_error": True, "result": "overloaded", "session_id": session,
                      "usage": {"input_tokens": 7, "output_tokens": 0}, "total_cost_usd": 0.5}))
    sys.exit(1)
# Usage and cost as running totals: turn n reports n times the figures of one call.
print(json.dumps({"result": "ok", "session_id": session, "is_error": False, "total_cost_usd": 0.25 * turn,
                  "usage": {"input_tokens": 10 * turn, "cache_creation_input_tokens": 0,
                            "cache_read_input_tokens": 100 * turn, "output_tokens": 5 * turn},
                  "modelUsage": {"claude-opus-5-5": {}}}))
'''


def test_claude_code(scratch: Path):
    from providers import claude_code
    bin_dir = scratch / "fake-bin"
    bin_dir.mkdir()
    (bin_dir / "claude").write_text(FAKE_CLAUDE, encoding="utf-8")
    (bin_dir / "claude").chmod(0o755)
    log = scratch / "fake-claude.jsonl"
    saved = dict(os.environ)
    os.environ.update(PATH=f"{bin_dir}:{os.environ['PATH']}", FAKE_LOG=str(log), CLAUDECODE="1",
                      CLAUDE_CODE_SESSION_ID="parent", CLAUDE_EFFORT="max", MAX_THINKING_TOKENS="9",
                      CLAUDE_CONFIG_DIR=str(Path.home() / ".claude"))
    try:
        first, state = claude_code.call("claude-opus-5-5", "high", "sys", "one", {"cell": "t"}, "running total", "running total")
        second, state = claude_code.call("claude-opus-5-5", "high", "sys", "two", state, "running total", "running total")
        try:
            claude_code.call("claude-opus-5-5", "high", "sys", "fail", state, "running total", "running total")
            failed = None
        except claude_code.ProviderError as error:
            failed = error
    finally:
        os.environ.clear()
        os.environ.update(saved)
    calls = [json.loads(line) for line in log.read_text().splitlines()]
    one = {"input": 10, "cache_write": 0, "cache_read": 100, "output": 5, "cost_usd": 0.25}
    check(first["usage"] == one and second["usage"] == one,
          "claude_code: running totals are turned into the figures of each call")
    check(failed is not None and failed.usage is not None and failed.raw.get("result") == "overloaded",
          "claude_code: a call that fails is raised with what is known of its usage")
    check(all(c["files"] == [] and not Path(c["cwd"]).resolve().is_relative_to(ROOT) for c in calls),
          "claude_code: every call starts in an empty directory outside the repository")
    places = {c["cwd"] for c in calls}
    check(len(places) == 1 and not any(m.lower() in p.lower() for p in places for m in ("trama", "eval", "call-")),
          "claude_code: every call starts at the same path, whose name says nothing of the project")
    gone = {"CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CLAUDE_EFFORT", "MAX_THINKING_TOKENS"}
    check(all(not gone & set(c["env"]) and "CLAUDE_CONFIG_DIR" in c["env"] for c in calls),
          "claude_code: the caller's Claude Code variables are left out, and the login's directory kept")
    flags = calls[1]["args"]
    check(all(f in flags for f in ("-p", "--safe-mode", "--strict-mcp-config")) and flags[flags.index("--tools") + 1] == ""
          and "--resume" not in calls[0]["args"] and flags[flags.index("--resume") + 1] == "s1",
          "claude_code: no tools, no servers, safe mode, and a correction continues the same conversation")
    # This process made calls above, so it holds the directory: a runner started now must refuse.
    second_runner = run(["calibrate", "busy", "--provider", "claude_code", "--out", str(scratch / "busy")],
                        {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"})
    check(second_runner.returncode != 0 and "already calling the model" in second_runner.stdout + second_runner.stderr
          and not (scratch / "busy" / "calibration.json").exists(),
          "a second runner refuses to start while another process calls through the same directory, and says why")


def test_pieces():
    check(cell.extract_code("text\n```python\na = 1\n```\nmore\n```python\nb = 2\n```\n") == "b = 2\n",
          "the last complete code block of an answer is taken")
    check(cell.extract_code("```python\nunclosed") is None and cell.extract_code("no code") is None,
          "an answer with no complete block has no code")
    long = "\n".join(f"line {i}" for i in range(100))
    out = cell.cut(long, {"lines": 60, "chars": 4000})
    check(out.count("\n") == 60 and out.endswith("[40 more lines cut]"), "feedback is cut at sixty lines, and says so")
    out = cell.cut("x" * 3000 + "\n" + "y" * 3000, {"lines": 60, "chars": 4000})
    check(len(out) < 4100 and out.endswith("[1 more lines cut]"), "feedback is cut at four thousand characters")
    check(cell.plain('f(vec![5_i64], "a5_i64".to_string())') == 'f(vec![5], "a5_i64".to_string())',
          "the examples shown in Rust lose the driver's suffixes, and strings are left alone")
    quoted = {"text": "Your email (someone@example.org) is private.", "raw": {"result": "a.b@c.io"}}
    check("@" not in json.dumps(run_module.without_emails(quoted)),
          "the calibration's context answer is written without the email addresses the model quoted")
    answer = "Here it is:\n- **Working directory**: /tmp/call\n- Account email: someone@example.org\n* date: 2026-12-17\nno colon here"
    check(run_module.context_kinds(answer) == ["working directory", "account email", "date"],
          "the calibration records the kinds of thing the model was given, and not their values")
    check("/tmp/call" not in json.dumps(run_module.without_answer({"result": answer, "usage": {"output_tokens": 9}})),
          "the raw object of the context call is kept without its answer")
    with tempfile.TemporaryDirectory() as directory:
        odd = {"raw": "a\u2028b\u2029c\u0085d"}
        path = Path(directory) / "calls.jsonl"
        run_module.append_jsonl(path, odd)
        run_module.append_jsonl(path, odd)
        check(run_module.load_jsonl(path) == [odd, odd] == summarise.load(path),
              "an answer that holds U+2028, U+2029 or U+0085 is read back whole")
    check(run_module.busy(17, 16) and not run_module.busy(16, 16), "more runnable processes than cores is a busy machine")
    paths = run_module.task_paths("fixed")
    whole = sum(run_module.size_share([p]) == 1 for p in paths)
    shares = [run_module.size_share([p] + [q for q in paths if q != p]) for p in paths]
    check(whole == len(paths) and min(shares) < 1 < max(shares),
          "the projection is scaled by the size of the pilot's task beside the set's")


def loop_task(name: str) -> tuple:
    folder = ROOT / "docs" / "eval" / "tasks" / "loop"
    return (json.loads((folder / "fixed" / f"{name}.json").read_text(encoding="utf-8")),
            (folder / "solutions" / f"{name}.py").read_text(encoding="utf-8"))


def test_shapes():
    """Tasks with several functions, or with operations on one value (T-017), in the box."""
    def ran(name, *changes, cases=None):
        one, text = loop_task(name)
        for before, after in changes:
            if text.count(before) != 1:
                raise ValueError(f"{before!r} is not once in {name}")
            text = text.replace(before, after)
        cases = cases(one) if cases else drive.cases_of(one)
        return one, box.run(one, "python", text, cases)

    def verdicts(result):
        return {c["verdict"] for c in result["cases"]}

    check(verdicts(ran("circular-buffer")[1]) == {"ok"}, "a task of operations on one value is solved in the box by its reference")
    one, result = ran("circular-buffer", ('raise Failure("the buffer is full")', "return"))
    wrong = [c for c in result["cases"] if c["verdict"] == "wrong"]
    check(wrong and wrong[0]["got"] == "at step 2, `write`: no failure",
          "a step that does not fail when it must is wrong, and the feedback names the step")
    said = cell.feedback({"built": True, "build_output": "", "cases": result["cases"][:len(one["examples"])]}, "python")
    check("at step 2, `write`: no failure" in said, "the model is told which step went wrong")
    result = ran("circular-buffer", ("self.used == 0:", "True:"))[1]
    check("at step 2, `read`: the declared failure" in [c["got"] for c in result["cases"]],
          "a step that fails when it must not is wrong")
    result = ran("circular-buffer", ("return item", "return str(item)"))[1]
    check("at step 2, `read`: '1'" in [c["got"] for c in result["cases"]], "a step's value of another type is wrong, and shown")
    result = ran("linked-list", ("return self.size", "raise ValueError()"))[1]
    check("crashed" in verdicts(result), "a step that raises anything else is a crash")
    check(verdicts(ran("custom-set", ("return set1 + difference(set2, set1)", "return (set1 + difference(set2, set1))[::-1]"))[1]) == {"ok"},
          "a function whose result has no order is compared without it")
    result = ran("custom-set", ("return [element for element in set1 if contains(set2, element)]", "return set1 + set1"))[1]
    check("wrong" in verdicts(result), "elements repeated in a result without order are wrong")
    result = ran("palindrome-products", ("return Palindrome(product, pairs)", "return Palindrome(product, pairs[::-1])"))[1]
    check(verdicts(result) == {"ok"}, "a list inside a record is compared without order")
    result = ran("palindrome-products", ("pairs.append((a, product // a))", "pairs.append((product // a, a))"))[1]
    check("wrong" in verdicts(result), "the order inside a pair still counts")
    for path in run_module.task_paths("loop/fixed"):
        one, text = loop_task(path.stem)
        reporter = drive.python_reporter(one, drive.cases_of(one))
        if any(word in reporter for word in ("expected", "'fails'", '"fails"')):
            check(False, f"{path.stem}: its reporter names an expected value")
    prompt = cell.first_prompt(loop_task("bowling")[0], "python")
    hidden = loop_task("bowling")[0]["vectors"][0]
    check(f"`score()` returns `{hidden['steps'][-1].get('expected')}`" not in prompt.split("Examples:")[1],
          "the prompt of such a task does not show a hidden case")


def test_trama(scratch: Path):
    """The TRAMA arm (T-010): what is shown, the parser as the judge, and the two tables."""
    if not trama.BINARY.exists():
        check(False, "target/release/trama is built (cargo build --release)")
        return
    problems = []
    for path in run_module.task_paths("fixed") + run_module.task_paths("confirm"):
        one = json.loads(path.read_text(encoding="utf-8"))
        shown = [line[3:].split("` ")[0] for line in trama.example_lines(one).split("\n")]
        if trama.errors(trama.header(one["function"]) + "law shown() = " + " && ".join(f"0 == {s}" for s in shown) + "\n"):
            problems.append(path.stem)
    check(not problems, "the file to start from and the examples of every task parse as TRAMA " + str(problems or ""))
    check(trama.string('a{b}"\n') == '"a\\{b\\}\\"\\n"', "a brace in a value is escaped, so that it does not interpolate")
    text = trama.reference()
    check("<!--" not in text and not any(w in text for w in ("trama_put", "trama_view", "trama_find", "trama_run", "handle")),
          "the reference says nothing of tools")
    good = "fn f(xs: [Int]) -> Int = sum(xs)\n"
    check(trama.judge(good)["built"] and trama.errors("fn f(xs: [Int]) -> Int {\n  len(xs) +\n}\n").startswith("error T1001 3:1"),
          "a canonical text parses, and one with a token removed is rejected at its place")
    invented = "```trama\nfn is_isogram(phrase: Str) -> Bool = zip_all(chars(phrase))\n```"
    broken = "```trama\nfn is_isogram(phrase: Str) -> Bool {\n  len(phrase) +\n}\n```"
    cells = {"calibration/a": ["1 2 3", "ok"], "calibration/b": ["1 2 3"], "calibration/context": ["nothing"]}
    for path in run_module.task_paths("fixed"):
        cells |= {f"{path.stem}/trama/1": [invented], f"{path.stem}/trama/2": [broken, "no code", invented]}
    folder = scratch / "trama"
    folder.mkdir()
    env = base_env(script_file(folder, {"version": "scripted 1", "cells": cells}))
    args = ["--provider", "scripted", "--out", str(folder / "run")]
    run(["calibrate", "scripted"] + args, env)
    more = ["--languages", "trama", "--calls", "100", "--accept-projection"]
    done = run(["cells", "scripted"] + more + args, env)
    text = summarise.summary(folder / "run") if done.returncode == 0 else done.stdout
    check("First attempts that parse: 11 of 22; sample 1: 11 of 11; sample 2: 0 of 11." in text and "| Solved | not judged |" in text,
          "a run of TRAMA says what parses and calls nothing solved")
    check("| `zip_all` | 11 | 22 |" in text and "| T1001 expected an expression, found `}` | 11 | 11 |" in text
          and "| no code block | 11 | 11 |" in text, "the names reached for and the errors are counted by task and by answer")
    check(json.loads((folder / "run" / "run.json").read_text())["prompts"].get("reference") is not None,
          "the run records the hash of the reference")


def test_variants(scratch: Path):
    """The variants of T-027: what each changes, the judge that runs TRAMA, and a conversation over several tasks."""
    plain = cell.system_text("trama")
    texts = {name: cell.system_text(*cell.variant_of(name)) for name in ("trama@settled", "trama@direct", "trama@checked", "python@long", "python@low")}
    check(texts["python@low"] == cell.system_text("python") and texts["trama@direct"].endswith(plain.split("\n\n", 1)[1])
          and texts["trama@settled"] != plain and len(texts["python@long"]) > 6000, "a variant changes the system text it says and no other")
    refused = []
    for name in ("python@settled", "trama@nothing", "cobol", "python@note"):
        try:
            cell.variant_of(name) if "@" in name else cell.variant_of(name + "@low")
        except ValueError:
            refused.append(name)
    check(len(refused) == 4, "a variant that does not exist, or not for that language, is refused")
    one = task("isogram")
    good = ("fn is_isogram(phrase: Str) -> Bool {\n  let cs = phrase |> lower |> chars |> filter(c => c != \" \" && c != \"-\")\n"
            "  len(uniq(cs)) == len(cs)\n}\n")
    judged = [trama.judge_running(text, one, len(one["examples"])) for text in
              (good, good.replace("==", "!="), good.replace("len(cs)", "to_int(len(cs))"), good.replace("lower", ""), good.replace("len(uniq(cs)) ==", "[1][3] =="))]
    kinds = [("refused" if not r["built"] else ",".join(sorted({c["verdict"] for c in r["cases"]}))) for r in judged]
    check(kinds == ["ok", "wrong", "refused", "refused", "crashed"] and len(judged[0]["cases"]) == len(one["examples"]),
          f"the evaluator judges the examples alone: right, wrong, ill typed, not parsed, out of range {kinds}")
    typed = [trama.judge_running(good.replace("let cs =", f"let cs: {t} ="), one, len(one["examples"]), True) for t in ("[Str]", "[Int]", "[")]
    check([t["built"] for t in typed] == [True, False, False] and "T3001 2:" in typed[1]["build_output"] and "is not a type" in typed[2]["build_output"]
          and cell.variant_of("trama@typed+low")[1] == {**cell.variant_of("trama@typed")[1], "effort": "low"},
          "a type written on a variable is checked, and two variants join")
    arm = task("armstrong-numbers")
    lean = ("fn is_armstrong_number(number: Int) -> Bool {\n  let ds = chars(to_str(number)) |> map(parse_int)\n"
            "  let n: Nat = len(ds)\n  number >= 0 && abs(number) == sum_by(ds, d => pow(d, n)) && n - 20 < 0\n}\n")
    got = [trama.judge_running(text, arm, len(arm["examples"]), True, trial) for text, trial in
           ((lean, "lean"), (lean, None), (lean.replace("n - 20 < 0", "len(take(ds, n - 20)) == 0"), "lean"))]
    check([g["built"] for g in got] == [True, False, True] and {c["verdict"] for c in got[0]["cases"]} == {"ok"}
          and any("negative" in str(c["stderr"]) for c in got[2]["cases"]), "the lean trial has one whole number, `pow` and `abs`, and only there")
    apart = lean.replace(" && n - 20 < 0", "")
    got = [trama.judge_running(text, arm, len(arm["examples"]), True, "lean-nat")["built"] for text in (apart, apart.replace("number >= 0", "number >= n"))]
    cipher = task("rotational-cipher", "confirm")
    shift = ("fn shift(c: Str, first: Str, key: Int) -> Str = chr(ord(first) + to_nat(mod(to_int(ord(c) - ord(first)) + key, 26)))\n"
             "fn rotate(text: Str, shift_key: Int) -> Str {\n  var out = \"\"\n  for (c, l) in zip(chars(text), chars(lower(text))) {\n"
             "    out += if l >= \"a\" && l <= \"z\" { shift(c, if c == l { \"a\" } else { \"A\" }, shift_key) } else { c }\n  }\n"
             "  match index_of(slice([4, 5, 6], 1, 3), 6) {\n    Some(i) => replace(out, \"~\", to_str(i + to_nat(round(sqrt(4.0)))))\n    None => \"\"\n  }\n}\n")
    lib = trama.judge_running(shift, dict(cipher, examples=cipher["examples"] + cipher["vectors"]), 99, True, "hebra-lib")
    check(lib["built"] and {c["verdict"] for c in lib["cases"]} == {"ok"} and not trama.judge_running(shift, cipher, 2, True, "lean-nat")["built"],
          "`hebra-lib` has the functions added, and only it")
    freed = 'fn rotate(text: Str, shift_key: Int) -> Str {\n  let plan = "a {text}"\n  let tool = plan\n  drop_first(tool)\n}\nfn drop_first(plan: Str) -> Str = slice(plan, 2, len(plan))\n'
    check(trama.judge_running(freed, cipher, 1, True, "hebra-lib")["built"] and not trama.judge_running(freed, cipher, 1, True, "lean-nat")["built"],
          "`hebra-lib` lets `plan` and `tool` be names")
    half = lambda e: trama.judge_running(f"fn rotate(text: Str, shift_key: Int) -> Str {{\n  let n = 3\n  {e}\n  text\n}}\n", cipher, 1, True, "hebra-long")["built"]  # noqa: E731
    check([half(e) for e in ("let h = shift_key // 2", "let h = shift_key // n", "let h = (shift_key // 2) + 1", "let h = shift_key // 2 + 1", "let h = 1 // count",
                             "let h = 1 // 2 of them", "let h = \"a // 2\"")] == [False] * 4 + [True] * 3, "`hebra-long` refuses `x // 2`, and no comment")
    late = ("type Item(name: Str, state: Str)\ntype Other(state: Str)\nfn rotate(text: Str, shift_key: Int) -> Str {\n  var items = []\n  var m = [:]\n  for c in chars(text) {\n"
            "    for i in range(0, len(items)) {\n      if items[i].state == \"new\" { items[i] = items[i] with (state: \"old\") }\n    }\n"
            "    items += [Item(name: c, state: \"new\")]\n    m[c] = len(items)\n  }\n  m = remove(m, \"zz\")\n"
            "  if len(keys(m)) == len(values(m)) { join(map(items, i => i.name), \"\") } else { \"\" }\n}\n")
    same = {"id": "x", "function": cipher["function"], "compare": {}, "vectors": [], "examples": [{"description": "", "input": {"text": "abc", "shift_key": 0}, "expected": "abc"}]}
    done = trama.judge_running(late, same, 1, True, "hebra-long")
    check(done["built"] and done["cases"][0]["verdict"] == "ok" and not trama.judge_running(late, same, 1, True, "hebra-lib")["built"],
          "`hebra-long` reads a field before the text says of what, joins lists and removes keys")
    check(got == [True, False], "with `lean-nat`, `pow` takes either and `Nat` and `Int` stay apart")
    pig = task("pig-latin")
    habit = ("fn joined(xs: [Str]) -> Str {\n  var out = \"\"\n  for x in xs {\n    match find(x, \"!\") {\n      Some(i) => return out + \"(\" // stop\n"
             "      None => { out += x + \"ay\" }\n    }\n  }\n  out\n}\n\nfn translate(phrase: Str) -> Str = joined(words(phrase))\n")
    got = [trama.judge_running(text, pig, len(pig["examples"]), True, trial) for text, trial in
           ((habit, "lean"), (habit, None), (habit.replace('x + \"ay\"', 'x + 1'), "lean"))]
    check([g["built"] for g in got] == [True, False, False] and "T3001" in got[2]["build_output"],
          "the lean trial takes `=> return x` and `+` between texts, and not a text plus a number")
    folder = scratch / "variants"
    folder.mkdir()
    cells = {"calibration/a": ["1 2 3", "ok"], "calibration/b": ["1 2 3"], "calibration/context": ["nothing"]}
    for path in run_module.task_paths("fixed"):
        cells[f"{path.stem}/trama@conversation/1"] = ["no code", f"```trama\n{good}```"]
    env = base_env(script_file(folder, {"version": "scripted 1", "cells": cells}))
    args = ["--provider", "scripted", "--out", str(folder / "run")]
    run(["calibrate", "scripted"] + args, env)
    more = ["--languages", "trama@conversation", "--samples", "1", "--accept-projection"]
    first = run(["cells", "scripted", "--calls", "8"] + more + args, env)
    done = run(["cells", "scripted", "--calls", "100"] + more + args, env)
    calls = [json.loads(l) for l in (folder / "run" / "calls.jsonl").read_text().split("\n") if l]
    seen = [c["usage"]["cache_read"] for c in calls]
    check(first.returncode == 2 and done.returncode == 0 and len(calls) == 22 and seen == sorted(seen) and seen[-1] > seen[0],
          "a conversation goes on from task to task, and from one sitting to the next")


def run(args: list, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(RUN + args, capture_output=True, text=True, env=env, cwd=ROOT)


def script_file(directory: Path, script: dict) -> Path:
    path = directory / "script.json"
    path.write_text(json.dumps(script), encoding="utf-8")
    return path


def base_env(script: Path) -> dict:
    env = {k: v for k, v in os.environ.items() if k not in run_module.ELSEWHERE}
    env["TRAMA_SCRIPT"] = str(script)
    return env


def test_refusals(scratch: Path, script: dict):
    env = base_env(script_file(scratch, script))
    common = ["--provider", "scripted", "--out", str(scratch / "refused")]
    refused = [name for name in run_module.ELSEWHERE
               if (lambda d: d.returncode != 0 and name in d.stdout)(run(["cells", "scripted"] + common, env | {name: "1"}))]
    check(refused == run_module.ELSEWHERE, f"refuses when a variable that sends the calls elsewhere is set ({', '.join(refused)})")
    done = run(["calibrate", "scripted"] + common, env | {"ANTHROPIC_API_KEY": "x"})
    check(done.returncode != 0 and "ANTHROPIC_API_KEY" in done.stdout, "the calibration refuses too when ANTHROPIC_API_KEY is set")
    expectation = ROOT / "docs" / "eval" / "runs" / "scripted" / "expectation.md"
    kept = expectation.read_text(encoding="utf-8")
    try:
        expectation.write_text(kept + "\nA line added after the commit.\n", encoding="utf-8")
        done = run(["cells", "scripted"] + common, env)
    finally:
        expectation.write_text(kept, encoding="utf-8")
    check(done.returncode != 0 and "has changed since the last commit" in done.stdout,
          "refuses when expectation.md has changed since the last commit")
    done = run(["cells", "scripted", "--set", "held-back", "--provider", "scripted", "--out",
                str(ROOT / "docs" / "eval" / "runs" / "never-written")], env)
    check(done.returncode != 0 and "outside the repository" in done.stdout
          and not (ROOT / "docs" / "eval" / "runs" / "never-written").exists(),
          "refuses a run of the held-back set whose directory is inside the repository")
    done = run(["cells", "no-such-run"] + common, env)
    check(done.returncode != 0 and "not in the last commit" in done.stdout, "refuses when expectation.md is not committed")
    done = run(["cells", "scripted"] + common, env | {"TRAMA_DOCKER": "/nonexistent/docker"})
    check(done.returncode != 0 and "Docker" in done.stdout, "refuses when Docker does not answer")
    changing = dict(script, version_after={"calls": 6, "version": "scripted 2"})
    env = base_env(script_file(scratch, changing))
    out = scratch / "changing"
    run(["calibrate", "scripted", "--provider", "scripted", "--out", str(out)], env)
    done = run(["cells", "scripted", "--provider", "scripted", "--out", str(out), "--languages", "python",
                "--samples", "1", "--accept-projection"], env)
    check(done.returncode != 0 and "version called changed" in done.stdout, "stops when the version called changes")
    env = base_env(script_file(scratch, dict(script, version="scripted 2")))
    done = run(["calibrate", "scripted", "--provider", "scripted", "--out", str(out)], env)
    first = json.loads((out / "calibration.json").read_text(encoding="utf-8"))
    check(done.returncode == 0 and first["version"] == "scripted 1" and (out / "calibration-scripted_2.json").exists(),
          "a calibration after the version changed is written beside the first, which is kept")
    done = run(["cells", "scripted", "--provider", "scripted", "--out", str(out), "--languages", "python",
                "--samples", "1", "--calls", "2"], env)
    versions = json.loads((out / "run.json").read_text(encoding="utf-8"))["versions"]
    check("goes on with 'scripted 2'" in done.stdout and versions == ["scripted 1", "scripted 2"],
          "with the same floor, the run goes on with the new version, and records both")
    moved = json.loads((out / "calibration-scripted_2.json").read_text(encoding="utf-8"))
    (out / "calibration-scripted_2.json").write_text(json.dumps(dict(moved, floor=moved["floor"] + 1)), encoding="utf-8")
    done = run(["cells", "scripted", "--provider", "scripted", "--out", str(out), "--languages", "python",
                "--samples", "1", "--calls", "2"], env)
    check(done.returncode != 0 and "start a new run" in done.stdout, "with another floor, the run does not go on")
    env = base_env(script_file(scratch, dict(script, model_after={"calls": 5, "model": "another-model"})))
    out = scratch / "model"
    run(["calibrate", "scripted", "--provider", "scripted", "--out", str(out)], env)
    done = run(["cells", "scripted", "--provider", "scripted", "--out", str(out), "--languages", "python",
                "--samples", "1", "--accept-projection"], env)
    check(done.returncode != 0 and "another-model" in done.stdout, "stops when another model answers")
    told = dict(script, cells=dict(script["cells"], **{"calibration/context": ["The project TRAMA and its AGENTS.md."]}))
    env = base_env(script_file(scratch, told))
    out = scratch / "told"
    done = run(["calibrate", "scripted", "--provider", "scripted", "--out", str(out)], env)
    refused = run(["cells", "scripted", "--provider", "scripted", "--out", str(out)], env)
    check(done.returncode != 0 and "markers TRAMA, AGENTS.md" in done.stdout and "did not pass" in refused.stdout,
          "a calibration whose context check names the project fails, and the run refuses it")


def test_modes(scratch: Path, script: dict):
    """The same cell with usage and cost reported per call and as running totals: the calibration finds
    each mode, and the calls recorded are the same."""
    key = "alphametics/python/1"
    three = script["cells"]["alphametics/python/2"]
    usages, modes = [], []
    for total in (False, True):
        env = base_env(script_file(scratch, dict(script, running_total=total, cells=dict(script["cells"], **{key: three}))))
        out = scratch / f"modes-{total}"
        args = ["--provider", "scripted", "--out", str(out)]
        run(["calibrate", "scripted"] + args, env)
        cal = json.loads((out / "calibration.json").read_text(encoding="utf-8"))
        modes.append((cal["usage_mode"], cal["cost_mode"]))
        run(["cells", "scripted", "--languages", "python", "--samples", "1", "--calls", "4"] + args, env)
        usages.append([c["usage"] for c in map(json.loads, (out / "calls.jsonl").read_text().splitlines())])
    check(modes == [("per call", "per call"), ("running total", "running total")],
          f"the calibration finds usage and cost per call, and as running totals ({modes})")
    check(len(usages[0]) == 3 and usages[0] == usages[1],
          "reported as running totals, the usage of every call is recorded as if reported per call")


def test_ceiling(scratch: Path, script: dict):
    """A cell whose answers are long and hold no code passes the ceiling: the run stops before the next."""
    huge = ["x" * 160_000] * 4
    cells = dict(script["cells"], **{"armstrong-numbers/python/1": huge})
    env = base_env(script_file(scratch, dict(script, cells=cells)))
    out = scratch / "ceiling"
    args = ["--provider", "scripted", "--out", str(out), "--languages", "python", "--samples", "1"]
    run(["calibrate", "scripted"] + args[:4], env)
    done = run(["cells", "scripted", "--accept-projection"] + args, env)
    verdicts = (out / "verdicts.jsonl").read_text().splitlines()
    check(done.returncode == 2 and "ceiling of 150,000 output tokens would be passed" in done.stdout and len(verdicts) == 2,
          "the run stops before a cell once the ceiling on output tokens would be passed")
    cells = dict(script["cells"], **{"alphametics/python/1": huge})
    env = base_env(script_file(scratch, dict(script, cells=cells)))
    out = scratch / "projection"
    args = ["--provider", "scripted", "--out", str(out), "--languages", "python", "--samples", "1"]
    run(["calibrate", "scripted"] + args[:4], env)
    done = run(["cells", "scripted", "--accept-projection"] + args, env)
    check(done.returncode == 1 and "projection is above the ceiling" in done.stdout,
          "a pilot that projects past the ceiling stops the run, even with --accept-projection")


def test_resume(scratch: Path, script: dict):
    out = scratch / "resume"
    key = "alphametics/python/1"
    short = dict(script, cells=dict(script["cells"], **{key: [script["cells"]["alphametics/python/2"][1]]}))
    env = base_env(script_file(scratch, short))
    args = ["--provider", "scripted", "--out", str(out)]
    run(["calibrate", "scripted"] + args, env)
    done = run(["cells", "scripted", "--languages", "python", "--samples", "1"] + args, env)
    check(done.returncode == 1 and "will be thrown away" in done.stdout, "a failed call stops the run in the middle of a cell")
    env = base_env(script_file(scratch, script))
    done = run(["cells", "scripted", "--languages", "python", "--samples", "1"] + args, env)
    discarded = [json.loads(line) for line in (out / "discarded.jsonl").read_text().splitlines()]
    verdicts = [json.loads(line) for line in (out / "verdicts.jsonl").read_text().splitlines()]
    check("1 interrupted cell(s) thrown away" in done.stdout and {d["cell"] for d in discarded} == {key}
          and verdicts[0]["cell"] == key and verdicts[0]["attempts"] == 1,
          "the interrupted cell is thrown away, counted, and played again")
    check([("failed" in d, d["attempt"]) for d in discarded] == [(False, 1), (True, 2)],
          "the call that failed is recorded, with its attempt, among the calls thrown away")
    check(done.returncode == 3 and "stopped for a yes" in done.stdout, "after the pilot the run stops for a yes")


def test_scripted_run(scratch: Path, script: dict, write: bool):
    out = scratch / "scripted"
    env = base_env(script_file(scratch, script))
    args = ["--provider", "scripted", "--out", str(out)]
    run(["calibrate", "scripted"] + args, env)
    first = run(["cells", "scripted"] + args, env)
    sittings = []
    while not sittings or sittings[-1].returncode == 2:
        sittings.append(run(["cells", "scripted", "--accept-projection"] + args, env))
    run(["calibrate", "scripted", "--end"] + args, env)
    made = [int(s.stdout.split(" calls this sitting")[0].split("; ")[-1]) for s in sittings]
    check(first.returncode == 3 and sittings[-1].returncode == 0 and len(sittings) == 3 and max(made) <= 35
          and all("limit of 35 calls" in s.stdout for s in sittings[:-1]),
          f"the scripted run stops after the pilot, then plays every cell in sittings of at most 35 calls ({made})")
    verdicts = [json.loads(line) for line in (out / "verdicts.jsonl").read_text().splitlines()]
    one = [v for v in verdicts if v["sample"] == 1]
    two = [v for v in verdicts if v["sample"] == 2]
    check(len(verdicts) == 44 and all(v["solved"] and v["attempts"] == 1 for v in one),
          "fed the reference solutions, every cell is solved in one attempt")
    check(all(v["solved"] and v["attempts"] == 3 and v["no_code"] == 1 for v in two),
          "fed no code, then a broken solution, then the reference, every cell takes the three attempts scripted")
    calls = (out / "calls.jsonl").read_text().splitlines()
    check(len(calls) == sum(v["attempts"] for v in verdicts) and not (out / "discarded.jsonl").exists(),
          "calls.jsonl holds one line for every call made")
    subprocess.run([sys.executable, str(HERE / "summarise.py"), str(out)], capture_output=True, check=True)
    target = ROOT / "docs" / "eval" / "runs" / "scripted" / "SUMMARY.md"
    produced = (out / "SUMMARY.md").read_text(encoding="utf-8").replace(f"`{out.name}`", "`scripted`")
    if write:
        target.write_text(produced, encoding="utf-8")
        print(f"      written to {target}")
    committed = target.read_text(encoding="utf-8") if target.exists() else ""
    check(produced == committed, "the scripted run reproduces docs/eval/runs/scripted/SUMMARY.md byte for byte")
    if produced != committed:
        (scratch.parent / "SUMMARY.produced.md").write_text(produced, encoding="utf-8")
        print(f"      the summary produced is kept in {scratch.parent / 'SUMMARY.produced.md'}")


def test_held_back_summary(scratch: Path):
    """A made-up run of the held-back set (no task of that set is read): totals only, and the hashes."""
    import hashlib
    out = scratch / "held-back-summary"
    out.mkdir()
    settings = {"set": "held-back", "languages": ["python", "rust"], "samples": 1, "model": "m", "effort": "high",
                "attempts": 4, "feedback": {}, "provider": "scripted", "prompts": {}, "versions": ["v"]}
    (out / "run.json").write_text(json.dumps(settings), encoding="utf-8")
    (out / "protocol.json").write_text((ROOT / "docs" / "eval" / "protocol.json").read_text(encoding="utf-8"), encoding="utf-8")
    usage = {"input": 10, "cache_write": 0, "cache_read": 90, "output": 50, "cost_usd": 0.01}
    calls, verdicts = [], []
    for task in ("made-up-one", "made-up-two"):
        for language in ("python", "rust"):
            key = f"{task}/{language}/1"
            calls.append({"cell": key, "attempt": 1, "usage": usage, "model": "m"})
            verdicts.append({"cell": key, "task": task, "language": language, "sample": 1, "attempts": 1,
                             "solved": True, "no_code": 0, "added": None})
    (out / "calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    (out / "verdicts.jsonl").write_text("".join(json.dumps(v) + "\n" for v in verdicts), encoding="utf-8")
    subprocess.run([sys.executable, str(HERE / "summarise.py"), str(out)], capture_output=True, check=True)
    text = (out / "SUMMARY.md").read_text(encoding="utf-8")
    hashes = all(f"`{hashlib.sha256((out / n).read_bytes()).hexdigest()}`" in text
                 for n in ("calls.jsonl", "verdicts.jsonl", "run.json", "protocol.json"))
    check("made-up" not in text and "Rust over Python" not in text and hashes,
          "the held-back set's summary names no task and gives the SHA-256 of every raw file")


def main(argv) -> int:
    if not box.docker_ready():
        print("Docker does not answer: these tests need it.")
        return 2
    scratch = Path(tempfile.mkdtemp(prefix="trama-test-runner-"))
    try:
        script = scripted.make(ROOT, "fixed", ["python", "rust"], 2)
        only = [part for part in ("--box", "--runs", "--scripted") if part in argv] or ["--box", "--runs", "--scripted"]
        if "--box" in only:
            test_pieces()
            test_claude_code(scratch)
            test_box()
            test_shapes()
            test_forgery()
        if "--runs" in only:
            test_trama(scratch)
            test_variants(scratch)
            test_refusals(scratch, script)
            test_resume(scratch, script)
            test_modes(scratch, script)
            test_ceiling(scratch, script)
            test_held_back_summary(scratch)
        if "--scripted" in only:
            test_scripted_run(scratch, script, "--write-summary" in argv)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    print(f"{len(failures)} failed" if failures else "all passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
