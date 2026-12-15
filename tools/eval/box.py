"""Run model-written code in a box (T-009): one container per candidate, and nothing of the machine.

A candidate and the driver of tools/eval/drive.py are written to a temporary directory, which the
container sees read-only at /src. Inside, they are copied to /work, a small in-memory directory; the
Rust file is built there, and each case is run under the protocol's time limit. The container has:

  --network none, a read-only root, an in-memory /work and /tmp, limits on memory, processes and CPU,
  no capabilities, no new privileges, the uid of the caller, and an environment emptied with `env -i`.

The images are those of docs/eval/protocol.json, pinned by digest. There is no way to run a candidate
outside the box from the runner; drive.py, which runs without one, is for the reference solutions.

Usage (a check of a candidate file, as the runner would judge it):
  python3 tools/eval/box.py TASK_FILE python|rust SOLUTION_FILE [--examples]
"""

import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import drive  # noqa: E402

BOX = drive.PROTOCOL["box"]
LIMIT = drive.PROTOCOL["time_limit_seconds_per_case"]
BUILD_LIMIT = BOX["build_seconds"]
KEEP = 4000  # characters kept of each case's output, and of the build's


class NoDocker(Exception):
    pass


def docker_ready() -> bool:
    """Whether Docker answers. The runner refuses to start without it."""
    if shutil.which(os.environ.get("TRAMA_DOCKER", "docker")) is None:
        return False
    probe = subprocess.run([os.environ.get("TRAMA_DOCKER", "docker"), "info", "--format", "{{.ServerVersion}}"],
                           capture_output=True, text=True)
    return probe.returncode == 0


def _script(language: str, count: int, mark: str) -> str:
    """The shell script run inside the box: build if Rust, then every case, then the outputs."""
    run = "python3 -I -B driver.py" if language == "python" else "./main"
    build = ""
    if language == "rust":
        flags = " ".join(drive.PROTOCOL["rust"]["flags"])
        build = (f"timeout -s KILL {BUILD_LIMIT} rustc {flags} -A warnings -o main main.rs >build.out 2>&1; "
                 f"code=$?; echo '{mark} build '$code; head -c {KEEP} build.out; echo; "
                 f"if [ $code -ne 0 ]; then exit 0; fi; ")
    # The container starts in /work; a `cd` would leave OLDPWD in the candidate's environment.
    return ("cp /src/* /work/ && " + build
            + f"i=0; while [ $i -lt {count} ]; do "
            + f"timeout -s KILL {LIMIT} {run} $i >out.$i 2>err.$i; code=$?; "
            + f"echo '{mark} case '$i' '$code; tail -c 200 out.$i; echo; echo '{mark} err'; tail -c {KEEP} err.$i; echo; "
            + "i=$((i+1)); done")


def run(task: dict, language: str, solution_text: str, cases: list) -> dict:
    """Builds and runs a candidate on `cases` (pairs of label and case) inside the box.

    Returns {"built": bool, "build_output": str, "cases": [{"label", "verdict", "stderr"}]}. A case is
    `crashed` when it was killed at the time limit, exited badly, or printed no verdict."""
    work = Path(tempfile.mkdtemp(prefix="trama-box-"))
    try:
        if language == "python":
            (work / "solution.py").write_text(solution_text, encoding="utf-8")
            (work / "driver.py").write_text(drive.python_program(task, cases), encoding="utf-8")
        else:
            (work / "main.rs").write_text(drive.rust_program(task, solution_text, cases), encoding="utf-8")
        os.chmod(work, 0o755)
        for f in work.iterdir():
            os.chmod(f, 0o644)
        mark = "@@" + secrets.token_hex(8)
        image = BOX["images"][language]
        path = BOX["path"][language]
        command = [os.environ.get("TRAMA_DOCKER", "docker"), "run", "--rm", "--network", "none", "--read-only",
                   "--tmpfs", f"/work:rw,exec,mode=1777,size={BOX['work_size']}",
                   "--tmpfs", f"/tmp:rw,exec,mode=1777,size={BOX['work_size']}",
                   "--memory", BOX["memory"], "--memory-swap", BOX["memory"], "--pids-limit", str(BOX["pids"]),
                   "--cpus", str(BOX["cpus"]), "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                   "--user", f"{os.getuid()}:{os.getgid()}", "-v", f"{work}:/src:ro", "-w", "/work",
                   image, "env", "-i", f"PATH={path}", "sh", "-c", _script(language, len(cases), mark)]
        limit = BUILD_LIMIT + len(cases) * (LIMIT + 2) + 60
        try:
            done = subprocess.run(command, capture_output=True, text=True, timeout=limit, errors="replace")
        except subprocess.TimeoutExpired:
            return {"built": True, "build_output": "",
                    "cases": [{"label": label, "verdict": "crashed", "stderr": "the box did not finish"} for label, _ in cases]}
        if done.returncode != 0 and mark not in done.stdout:
            raise NoDocker(f"docker run failed ({done.returncode}): {done.stderr.strip()[:500]}")
        return _parse(done.stdout, mark, cases)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _parse(stdout: str, mark: str, cases: list) -> dict:
    result = {"built": True, "build_output": "", "cases": []}
    blocks = stdout.split(mark)[1:]
    by_case = {}
    for block in blocks:
        head, _, body = block.partition("\n")
        words = head.split()
        if words[:1] == ["build"]:
            result["built"] = words[1] == "0"
            result["build_output"] = body.rstrip("\n")
        elif words[:1] == ["case"]:
            by_case[int(words[1])] = {"code": int(words[2]), "out": body.strip()}
        elif words[:1] == ["err"] and by_case:
            by_case[max(by_case)]["err"] = body.rstrip("\n")
    if not result["built"]:
        return result
    for n, (label, _) in enumerate(cases):
        got = by_case.get(n)
        if got is None:
            verdict, err = "crashed", ""
        else:
            word = got["out"].splitlines()[-1] if got["out"] else ""
            verdict = word if got["code"] == 0 and word in drive.VERDICTS else "crashed"
            err = got.get("err", "")
            if got["code"] in (124, 137):
                lines = [line for line in err.split("\n") if line.strip() != "Killed"]
                err = "\n".join(lines + [f"killed at the time limit of {LIMIT} s"]).strip()
        result["cases"].append({"label": label, "verdict": verdict, "stderr": err})
    return result


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 3 or args[1] not in ("python", "rust"):
        print(__doc__.split("Usage")[1], file=sys.stderr)
        return 2
    task = drive.with_added(json.loads(Path(args[0]).read_text(encoding="utf-8")), args[0])
    cases = drive.cases_of(task)
    if "--examples" in argv:
        cases = cases[:len(task["examples"])]
    result = run(task, args[1], Path(args[2]).read_text(encoding="utf-8"), cases)
    if not result["built"]:
        print("does not build")
        return 1
    for case in result["cases"]:
        print(f"{case['label']}: {case['verdict']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
