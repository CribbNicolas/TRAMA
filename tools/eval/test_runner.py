#!/usr/bin/env python3
"""Tests of the runner of the coarse tests (T-009). They call no model; they need Docker.

  python3 tools/eval/test_runner.py [--quick] [--write-summary]

- the box: no network, an empty environment, nothing of the machine readable, a read-only root, and a
  loop that never ends stopped at the time limit and reported as `crashed`, in Python and in Rust;
- the pieces of a cell: the code taken from an answer, the bound on feedback;
- the three refusals, and the stop when the version called changes;
- resuming: an interrupted cell is thrown away, counted, and played again;
- the scripted run of the fixed set reproduces docs/eval/runs/scripted/SUMMARY.md byte for byte, with
  every cell of sample 1 solved in one attempt and every cell of sample 2 in the three it was
  scripted to take. --quick leaves this one out (it takes about two minutes). --write-summary writes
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
from providers import scripted  # noqa: E402

RUN = [sys.executable, str(HERE / "run.py")]
failures = []


def check(condition: bool, what: str):
    print(("ok    " if condition else "FAIL  ") + what, flush=True)
    if not condition:
        failures.append(what)


def task(name: str) -> dict:
    path = ROOT / "docs" / "eval" / "tasks" / "fixed" / f"{name}.json"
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
    if sorted(os.listdir("/src")) != ["driver.py", "solution.py"]:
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


def run(args: list, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(RUN + args, capture_output=True, text=True, env=env, cwd=ROOT)


def script_file(directory: Path, script: dict) -> Path:
    path = directory / "script.json"
    path.write_text(json.dumps(script), encoding="utf-8")
    return path


def base_env(script: Path) -> dict:
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    env["TRAMA_SCRIPT"] = str(script)
    return env


def test_refusals(scratch: Path, script: dict):
    env = base_env(script_file(scratch, script))
    common = ["--provider", "scripted", "--out", str(scratch / "refused")]
    done = run(["cells", "scripted"] + common, env | {"ANTHROPIC_API_KEY": "x"})
    check(done.returncode != 0 and "ANTHROPIC_API_KEY" in done.stdout, "refuses when ANTHROPIC_API_KEY is set")
    done = run(["calibrate", "scripted"] + common, env | {"ANTHROPIC_API_KEY": "x"})
    check(done.returncode != 0 and "ANTHROPIC_API_KEY" in done.stdout, "the calibration refuses too when ANTHROPIC_API_KEY is set")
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
    check("1 interrupted cell(s) thrown away" in done.stdout and [d["cell"] for d in discarded] == [key]
          and verdicts[0]["cell"] == key and verdicts[0]["attempts"] == 1,
          "the interrupted cell is thrown away, counted, and played again")
    check(done.returncode == 3 and "stopped for a yes" in done.stdout, "after the pilot the run stops for a yes")


def test_scripted_run(scratch: Path, script: dict, write: bool):
    out = scratch / "scripted"
    env = base_env(script_file(scratch, script))
    args = ["--provider", "scripted", "--out", str(out)]
    run(["calibrate", "scripted"] + args, env)
    first = run(["cells", "scripted"] + args, env)
    second = run(["cells", "scripted", "--accept-projection", "--calls", "1000"] + args, env)
    run(["calibrate", "scripted", "--end"] + args, env)
    check(first.returncode == 3 and second.returncode == 0, "the scripted run stops after the pilot, then plays every cell")
    verdicts = [json.loads(line) for line in (out / "verdicts.jsonl").read_text().splitlines()]
    one = [v for v in verdicts if v["sample"] == 1]
    two = [v for v in verdicts if v["sample"] == 2]
    check(len(verdicts) == 44 and all(v["solved"] and v["attempts"] == 1 for v in one),
          "fed the reference solutions, every cell is solved in one attempt")
    check(all(v["solved"] and v["attempts"] == 3 and v["no_code"] == 1 for v in two),
          "fed no code, then a broken solution, then the reference, every cell takes the three attempts scripted")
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


def main(argv) -> int:
    if not box.docker_ready():
        print("Docker does not answer: these tests need it.")
        return 2
    scratch = Path(tempfile.mkdtemp(prefix="trama-test-runner-"))
    try:
        script = scripted.make(ROOT, "fixed", ["python", "rust"], 2)
        test_pieces()
        test_box()
        test_refusals(scratch, script)
        test_resume(scratch, script)
        if "--quick" not in argv:
            test_scripted_run(scratch, script, "--write-summary" in argv)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    print(f"{len(failures)} failed" if failures else "all passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
