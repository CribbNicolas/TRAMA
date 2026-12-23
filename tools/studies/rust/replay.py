"""Run each project's own tests over the changes of the agents that failed (T-030).

Usage:
  python3 tools/studies/rust/replay.py DIR TASK [TASK ..]    replays the tasks one after another
  python3 tools/studies/rust/replay.py DIR --show            what each run fails that the project's change passes

DIR holds drawn.json (drawn.mjs) and gets, for each task, <task>.pr.json and <task>.pr.diff (the
project's own change, from GitHub), work/<task>/ and <task>.replay.json. For each task the code is taken
at the commit the change started from. Then, for the project's change, for no change and for each drawn
patch: the patch goes on, the project's test files go over it, and the tests of the packages that the
project's change touches run. The project's change runs first and with the network, so that the
dependencies are there; it runs once more with none, and so does everything else. Nothing of an agent runs outside the container.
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

IMAGE = "trama-replay:1"   # the Dockerfile beside this file
TEST = re.compile(r"(^|/)tests?(/|\.rs$)|_tests?\.rs$|\.snap$|^testing/|^test-parity/")
LINE = re.compile(r"^test (.+?) \.\.\. (ok|FAILED|ignored)", re.M)
LIMIT = 2400   # seconds for one build and its tests


def sh(*command, cwd=None, text=None, check=True):
    done = subprocess.run(command, cwd=cwd, input=text, capture_output=True, text=True)
    if check and done.returncode:
        raise RuntimeError(f"{' '.join(command)[:120]}: {done.stderr[-600:]}")
    return done


def package_of(src: Path, file: str):
    for folder in (src / file).parents:
        manifest = folder / "Cargo.toml"
        if manifest.exists():
            found = re.search(r'^\[package\][^\[]*?^name\s*=\s*"([^"]+)"', manifest.read_text(encoding="utf-8"), re.M | re.S)
            if found:
                return found[1]
        if folder == src:
            return None
    return None


def cargo(work: Path, packages: list, network: bool) -> dict:
    name = "trama-replay-" + secrets.token_hex(6)
    names = " ".join(f"-p {p}" for p in packages)
    script = ("cd /w/src && (rustup show active-toolchain >/dev/null 2>&1 || rustup default stable >/dev/null 2>&1); "
              + ("cargo fetch >/dev/null 2>&1; " if network else "")
              + f"cargo test --no-fail-fast {'' if network else '--offline'} {names} 2>&1")
    command = ["docker", "run", "--rm", "--name", name, "--network", "bridge" if network else "none", "--memory", "5g", "--memory-swap", "7g", "--cpus", "6",
               "--pids-limit", "2048", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--user", f"{os.getuid()}:{os.getgid()}",
               "-v", f"{work}:/w", "-e", "HOME=/w/home", "-e", "CARGO_HOME=/w/cargo", "-e", "RUSTUP_HOME=/w/rustup", "-e", "CARGO_TARGET_DIR=/w/target",
               "-e", "CARGO_PROFILE_DEV_DEBUG=0", "-e", "CARGO_PROFILE_TEST_DEBUG=0", "-e", "CARGO_BUILD_JOBS=6", "-e", "INSTA_UPDATE=no", "-e", "CI=1",
               IMAGE, "bash", "-c", script]
    started = time.monotonic()
    try:
        said = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=LIMIT).stdout
    except subprocess.TimeoutExpired as error:
        subprocess.run(["docker", "kill", name], capture_output=True)
        said = (error.stdout or b"").decode(errors="replace") + "\nstopped at the limit of time"
    tests, at = {}, ""
    for part in re.split(r"^\s+(?=Running |Doc-tests )", said, flags=re.M):
        head = part.split("\n", 1)[0]
        at = re.sub(r"-[0-9a-f]{16}\)?$", "", head.split("/")[-1]) if head.startswith("Running") else head[:60]
        for test, result in LINE.findall(part):
            tests[f"{at}::{test}"] = result
    errors = re.findall(r"^error(?:\[E\d+\])?: .*(?:\n\s+-->.*)?", said, re.M)
    errors = [e for e in errors if not re.match(r"error: (test failed|\d+ targets? failed)", e)]
    return {"seconds": round(time.monotonic() - started), "tests": tests, "errors": errors[:12], "tail": said[-6000:]}


def whole(patch: str) -> str:
    """The patch with the empty line of context at its end, which the published table strips from some."""
    patch = patch if patch.endswith("\n") else patch + "\n"
    head = list(re.finditer(r"^@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@.*\n", patch, re.M))[-1]
    lines = patch[head.end():].split("\n")[:-1]
    old, new = (int(head[n] or 1) - sum(line[:1] in (" ", sign) for line in lines) for n, sign in ((1, "-"), (2, "+")))
    return patch + " \n" if old == new == 1 else patch


def replay(root: Path, task: str):
    out, work = root / f"{task}.replay.json", root / "work" / task
    rows = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    pull, change = json.loads((root / f"{task}.pr.json").read_text(encoding="utf-8")), (root / f"{task}.pr.diff").read_text(encoding="utf-8")
    src, url = work / "src", pull["base"]["repo"]["clone_url"]
    head = pull["head"]["sha"]
    if not (src / ".git").exists():
        src.mkdir(parents=True, exist_ok=True)
        for folder in ("home", "cargo", "rustup", "target"):
            (work / folder).mkdir(exist_ok=True)
        compared = json.loads(sh("gh", "api", f"repos/{pull['base']['repo']['full_name']}/compare/{pull['base']['sha']}...{head}").stdout)
        base = compared["merge_base_commit"]["sha"]
        sh("git", "init", "-q", cwd=src)
        sh("git", "fetch", "-q", "--depth", "1", url, base, cwd=src)
        sh("git", "tag", "base", "FETCH_HEAD", cwd=src)
        sh("git", "checkout", "-qf", "base", cwd=src)
        sh("git", "apply", "--whitespace=nowarn", "-", cwd=src, text=change)
        sh("git", "add", "-A", cwd=src)
        sh("git", "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qnm", "project", cwd=src)
        sh("git", "tag", "project", cwd=src)
    files = sh("git", "diff", "--name-only", "--no-renames", "base", "project", cwd=src).stdout.split("\n")[:-1]
    sh("git", "checkout", "-qf", "project", cwd=src)
    kept = [f for f in files if TEST.search(f) and not f.startswith("tasks/") and (src / f).exists()]
    packages = sorted({p for f in files if f.endswith((".rs", ".snap")) and not f.startswith("tasks/") and (p := package_of(src, f))})
    if not packages:
        raise RuntimeError(f"{task}: no package")
    drawn = [r for r in json.loads((root / "drawn.json").read_text(encoding="utf-8")) if r["task"] == task]
    for key, patch in [("project", None), ("again", None), ("nothing", "")] + [(r["id"], r["patch"]) for r in drawn]:
        if key in rows:
            continue
        sh("git", "checkout", "-qf", "project" if patch is None else "base", cwd=src)
        sh("git", "clean", "-qfd", cwd=src)
        how = "whole"
        if patch:
            patch = whole(patch)
            if sh("git", "apply", "--whitespace=nowarn", "-", cwd=src, text=patch, check=False).returncode:
                # a file the project does not keep, or one that is itself a test file taken from the project's change
                done = sh("git", "apply", "--whitespace=nowarn", "--reject", "-", cwd=src, text=patch, check=False)
                how = "in part: " + "; ".join(re.findall(r"Rejected.*|error: .*", done.stderr))[:500]
        if patch is not None:
            sh("git", "checkout", "project", "--", *kept, cwd=src)
        rows[key] = dict(cargo(work, packages, key == "project"), applied=how)
        counts = {k: list(rows[key]["tests"].values()).count(k) for k in ("ok", "FAILED")}
        print(task, key, counts, rows[key]["errors"][:2], rows[key]["seconds"], "s", how[:80], flush=True)
        out.write_text(json.dumps(rows, indent=1), encoding="utf-8")
        if key == "project" and not counts["ok"]:
            print(rows[key]["tail"][-1500:])
            rows.pop(key)
            out.write_text(json.dumps(rows, indent=1), encoding="utf-8")
            return
    shutil.rmtree(work / "target", ignore_errors=True)   # tens of gigabytes, made here


def failing(rows: dict, key: str) -> tuple:
    """(tests that worked before and fail now, tests of the change that fail), or None twice when it does not build."""
    passes, again, before, now = ({t for t, r in rows[k]["tests"].items() if r == "ok"} for k in ("project", "again" if "again" in rows else "project", "nothing", key))
    passes &= again   # a test that needs the network says nothing about a change that runs without it
    return sorted((passes & before) - now), sorted(passes - before - now)


def main():
    root = Path(sys.argv[1]).expanduser()
    if sys.argv[2] != "--show":
        for task in sys.argv[2:]:
            try:
                replay(root, task)
            except RuntimeError as error:
                print(task, "stopped:", error, flush=True)
        return
    for file in sorted(root.glob("*.replay.json")):
        rows = json.loads(file.read_text(encoding="utf-8"))
        for key in rows:
            if key not in ("project", "again", "nothing"):
                broke, missing = failing(rows, key)
                print(key, f"broke {len(broke)}, missing {len(missing)}", rows[key]["errors"][:1] if not rows[key]["tests"] else "", (broke + missing)[:3])


if __name__ == "__main__":
    main()
