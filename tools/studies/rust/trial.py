"""The same agent on the same tasks, with and without a list of cases made first (T-032).

Usage:
  python3 tools/studies/rust/trial.py warm DIR TASK [TASK ..]          builds the code as it was, once for each task
  python3 tools/studies/rust/trial.py play DIR TASK:ARM [TASK:ARM ..]  ARM is plain or cases
  python3 tools/studies/rust/trial.py score DIR TASK:ARM|TASK:nothing|TASK:project ..
  python3 tools/studies/rust/trial.py show DIR

DIR as replay.py leaves it. A run gets its own copy of the code before the change, with a history of one
commit, and of the build, in a container with no network. The agent is Claude Code with one tool, a shell
in that container (box.py), and none of the machine's settings. Set TRAMA_MODEL to choose the model.
DIR/trial/<task>.<arm>/ keeps the events, the patch, the list of cases and the score.
"""

import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "eval")]
import replay  # noqa: E402
from providers.claude_code import environment  # noqa: E402

CEILING, MINUTES = 400_000, 120
SYSTEM = "You are a software engineer at work on a Rust project. The repository is at /w/src in a container; your one tool runs commands there. The dependencies are fetched and the project is built already (CARGO_TARGET_DIR is set). Nobody answers questions: decide and finish."
PLAIN = """Resolve this issue in the repository at /w/src.

<issue>
{issue}
</issue>

Finish the whole of what it asks, and check your work with the project's own tests and those you add. Leave the changes in the working tree."""
CASES = PLAIN + """

Work in this order:
1. Read what you need, and before you change any code write the list of cases that the finished work will be checked against, in /w/cases.md. At most 15, the ones most worth checking. Cover both what the issue asks for and what works today and has to keep working. Each case is an exact input or situation and the exact result expected, marked "asked" when the issue says it and "assumed" when it is your reading.
2. Write the change, and turn each case into a test of the project.
3. Finish only when every case passes. A case may be dropped only when it proves wrong, with the reason written beside it in /w/cases.md; it may not be left as a known failure."""


def clear(folder: Path):
    """Removes a copy made here; Go keeps its modules read-only."""
    if folder.exists():
        subprocess.run(["chmod", "-R", "u+rwX", str(folder)], capture_output=True)
        shutil.rmtree(folder)


def docker(*command, **more):
    return subprocess.run(["docker", *command], capture_output=True, text=True, errors="replace", **more)


def packages_of(src: Path) -> tuple:
    files = replay.sh("git", "diff", "--name-only", "--no-renames", "base", "project", cwd=src).stdout.split("\n")[:-1]
    replay.sh("git", "checkout", "-qf", "project", cwd=src)
    replay.sh("git", "clean", "-qfd", cwd=src)
    kept = [f for f in files if replay.TEST.search(f) and not f.startswith("tasks/") and (src / f).exists()]
    return kept, sorted({p for f in files if f.endswith((".rs", ".snap")) and not f.startswith("tasks/") and (p := replay.package_of(src, f))})


def warm(root: Path, task: str):
    work, ready = root / "work" / task, root / "trial" / f"{task}.ready"
    if (ready / "done").exists():
        return
    _, packages = packages_of(work / "src")
    clear(ready)
    (ready / "src").mkdir(parents=True)
    archive = subprocess.run(["git", "archive", "base"], cwd=work / "src", capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", str(ready / "src")], input=archive, check=True)
    for command in (["init", "-q"], ["add", "-A", "-f"], ["-c", "user.name=dev", "-c", "user.email=dev@localhost", "commit", "-qnm", "The project"], ["tag", "start"]):
        replay.sh("git", *command, cwd=ready / "src")
    for folder in ("home", "cargo", "rustup"):
        shutil.copytree(work / folder, ready / folder, symlinks=True)
    (ready / "target").mkdir()
    row = replay.cargo(ready, packages, False)
    print(task, "ready:", list(row["tests"].values()).count("ok"), "ok,", row["errors"][:2], row["seconds"], "s", flush=True)
    if row["tests"]:
        (ready / "done").write_text("")


def spent(root: Path) -> int:
    return sum(json.loads(f.read_text())["output"] for f in (root / "trial").glob("*/live.json"))


def play(root: Path, task: str, arm: str):
    out, ready, name = root / "trial" / f"{task}.{arm}", root / "trial" / f"{task}.ready", "trama-trial-" + secrets.token_hex(6)
    if (out / "patch.diff").exists():
        return
    if spent(root) >= CEILING:
        return print(task, arm, "not played: the ceiling is reached", flush=True)
    out.mkdir(exist_ok=True)
    before = json.loads((out / "live.json").read_text())["output"] if (out / "live.json").exists() else 0   # a run cut short still counts
    box = out / "w"
    clear(box)
    subprocess.run(["cp", "-a", "--reflink=auto", str(ready), str(box)], check=True)
    issue = next(r["issue"] for r in json.loads((root / "drawn.json").read_text(encoding="utf-8")) if r["task"] == task)
    started = docker("run", "-d", "--rm", "--init", "--name", name, "--network", "none", "--memory", "5g", "--memory-swap", "7g", "--cpus", "6", "--pids-limit", "2048", "--cap-drop", "ALL",
                     "--security-opt", "no-new-privileges", "--user", f"{os.getuid()}:{os.getgid()}", "-v", f"{box}:/w",
                     *[x for e in ("HOME=/w/home", "CARGO_HOME=/w/cargo", "RUSTUP_HOME=/w/rustup", "CARGO_TARGET_DIR=/w/target", "CARGO_NET_OFFLINE=true", "CARGO_PROFILE_DEV_DEBUG=0", "CARGO_PROFILE_TEST_DEBUG=0", "CARGO_BUILD_JOBS=6", "CI=1") for x in ("-e", e)],
                     replay.IMAGE, "sleep", "infinity")
    if started.returncode:
        raise RuntimeError(started.stderr)
    try:
        empty = out / "empty"
        empty.mkdir(exist_ok=True)
        servers = json.dumps({"mcpServers": {"box": {"command": "python3", "args": [str(HERE / "box.py"), name]}}})
        command = ["claude", "-p", "--setting-sources=", "--model", os.environ["TRAMA_MODEL"], "--effort", "high", "--output-format", "stream-json", "--verbose", "--include-partial-messages",
                   "--tools", "", "--strict-mcp-config", "--mcp-config", servers, "--allowedTools", "mcp__box__bash", "--no-session-persistence", "--system-prompt", SYSTEM]
        env = dict(environment()[0], MCP_TOOL_TIMEOUT="1600000", MCP_TIMEOUT="60000")
        clock, output, last, steps, end = time.monotonic(), before, 0, 0, "finished"
        with open(out / "events.jsonl", "w", encoding="utf-8") as events, open(out / "stderr.txt", "w") as errors:
            agent = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errors, text=True, cwd=empty, env=env)
            agent.stdin.write((CASES if arm == "cases" else PLAIN).format(issue=issue))
            agent.stdin.close()
            result = {}
            for line in agent.stdout:
                event = json.loads(line)
                if event["type"] != "stream_event":
                    events.write(line)
                    events.flush()
                    result = event if event["type"] == "result" else result
                    continue
                if event["event"]["type"] == "message_start":
                    last, steps = 0, steps + 1
                if event["event"]["type"] == "message_delta":
                    now = event["event"]["usage"].get("output_tokens", 0)
                    output, last = output + now - last, now
                    (out / "live.json").write_text(json.dumps({"output": output}))
                    if spent(root) >= CEILING or time.monotonic() - clock > MINUTES * 60:
                        end = "stopped: " + ("the ceiling" if spent(root) >= CEILING else "the time")
                        agent.terminate()
                        break
            agent.wait()
        if end == "finished" and (not result or result.get("is_error")):
            raise RuntimeError(f"{task} {arm}: the agent did not finish: {str(result.get('result'))[:300]} {(out / 'stderr.txt').read_text()[:300]}")
        done = docker("exec", "-w", "/w/src", name, "bash", "-c", "git add -A >/dev/null 2>&1; git diff --cached --binary --no-renames start")
        cases = docker("exec", name, "cat", "/w/cases.md").stdout
        usage = result.get("usage") or {}
        (out / "run.json").write_text(json.dumps({"task": task, "arm": arm, "end": end, "output": output, "steps": steps, "seconds": round(time.monotonic() - clock), "usage": usage,
                                                  "cost_usd": result.get("total_cost_usd"), "models": list(result.get("modelUsage") or {}), "said": result.get("result")}, indent=1, ensure_ascii=False), encoding="utf-8")
        (out / "cases.md").write_text(cases, encoding="utf-8")
        (out / "patch.diff").write_text(done.stdout, encoding="utf-8")
        print(task, arm, end, f"{output:,} output, counted at the end {usage.get('output_tokens', 0):,}; {steps} steps, {round((time.monotonic() - clock) / 60)} min, patch {len(done.stdout):,}, cases {len(cases):,}; {spent(root):,} in all", flush=True)
    finally:
        docker("kill", name)
    clear(box)


def score(root: Path, task: str, arm: str):
    out, work = root / "trial" / f"{task}.{arm}", root / "work" / task
    if (out / "score.json").exists():
        return
    src, patch = work / "src", (out / "patch.diff").read_text(encoding="utf-8") if arm not in ("nothing", "project") else ""
    kept, packages = packages_of(src)
    if arm != "project":
        replay.sh("git", "checkout", "-qf", "base", cwd=src)
        replay.sh("git", "clean", "-qfd", cwd=src)
        if patch:
            replay.sh("git", "apply", "--whitespace=nowarn", "-", cwd=src, text=patch)
        replay.sh("git", "checkout", "project", "--", *kept, cwd=src)
    if not (work / "target").exists():
        subprocess.run(["cp", "-a", "--reflink=auto", str(root / "trial" / f"{task}.ready" / "target"), str(work / "target")], check=True)
    row = replay.cargo(work, packages, False)
    rows = dict(json.loads((root / f"{task}.replay.json").read_text(encoding="utf-8")), run=row)
    broke, missing = replay.failing(rows, "run")
    out.mkdir(exist_ok=True)
    (out / "score.json").write_text(json.dumps({"broke": broke, "missing": missing, "ok": list(row["tests"].values()).count("ok"), "errors": row["errors"], "tail": row["tail"]}, indent=1), encoding="utf-8")
    print(task, arm, "FINISHED" if row["tests"] and not broke and not missing else "not finished", f"broke {len(broke)}, missing {len(missing)}", (broke + missing)[:3], row["errors"][:2], row["seconds"], "s", flush=True)


def show(root: Path):
    total = {}
    for file in sorted((root / "trial").glob("*/run.json")):
        run, scored = json.loads(file.read_text(encoding="utf-8")), file.parent / "score.json"
        s = json.loads(scored.read_text(encoding="utf-8")) if scored.exists() else None
        good = bool(s and s["ok"] and not s["broke"] and not s["missing"])
        t = total.setdefault(run["arm"], [0, 0, 0, 0])
        for n, v in enumerate((1, good, run["output"], run["seconds"])):
            t[n] += v
        print(f"{run['task']:26} {run['arm']:6} {'FINISHED' if good else 'not scored' if not s else 'broke %d, missing %d' % (len(s['broke']), len(s['missing'])):22} {run['output']:>8,} output {run['steps']:>4} steps {run['seconds'] // 60:>4} min  {run['end']}")
    for arm, (n, good, output, seconds) in total.items():
        print(f"{arm}: {good} of {n} finished, {output:,} output tokens ({output // good if good else 0:,} for each finished), {seconds // 60} min")
    if len(total) == 2:
        print(f"cases over plain: {total['cases'][1] - total['plain'][1]:+d} finished (+2 asked), {total['cases'][2] / total['plain'][2]:.2f} times the output (1.5 at most)")


if __name__ == "__main__":
    what, root = sys.argv[1], Path(sys.argv[2]).expanduser().resolve()
    (root / "trial").mkdir(exist_ok=True)
    if what == "show":
        show(root)
    for item in sys.argv[3:]:
        try:
            {"warm": warm, "play": play, "score": score}[what](root, *item.split(":"))
        except RuntimeError as error:
            print(item, "stopped:", error, flush=True)
