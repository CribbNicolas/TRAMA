"""Run model-written code in a box (T-009): one container per candidate, and nothing of the machine.

A candidate and the reporter of tools/eval/drive.py are written to a temporary directory, which the
container sees read-only at /src. Inside, they are copied to /work, a small in-memory directory; the
Rust file is built there, and each case is run under the protocol's time limit. The container has:

  --network none, a read-only root, an in-memory /work and /tmp, limits on memory, processes and CPU,
  no capabilities, no new privileges, the uid of the caller, and an environment emptied with `env -i`.

The reporter prints the value the candidate's function returned; the box holds no expected value, and
the verdict is given here, outside it, by drive.judge. A candidate that writes to the box's output, or
changes the reporter for the cases after its own, can only change the values reported, and it never
sees the values they are compared with. The marker that separates the blocks of output is no secret.

What is read back from the box is bounded: the last line of each case's output up to 1 MB, 4,000
characters of each case's error output and of the build's, and in all a size set by the number of
cases. A box that prints more, or does not finish in time, is killed by name, and every case of it
is reported `crashed`.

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
KEEP = 4000  # characters kept of each case's error output, and of the build's
LINE = 1 << 20  # bytes kept of the last line of each case's output: the reporter's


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
    run = "python3 -I -B reporter.py" if language == "python" else "./main"
    build = ""
    if language == "rust":
        flags = " ".join(drive.PROTOCOL["rust"]["flags"])
        build = (f"timeout -s KILL {BUILD_LIMIT} rustc {flags} -A warnings -o main main.rs >build.out 2>&1 </dev/null; "
                 f"code=$?; echo; echo '{mark} build '$code; head -c {KEEP} build.out; echo; "
                 f"if [ $code -ne 0 ]; then exit 0; fi; ")
    # The container starts in /work; a `cd` would leave OLDPWD in the candidate's environment.
    return ("cp /src/* /work/ && " + build
            + f"i=0; while [ $i -lt {count} ]; do rm -rf out.$i err.$i; "
            + f"timeout -s KILL {LIMIT} {run} $i >out.$i 2>err.$i </dev/null; code=$?; "
            + f"echo; echo '{mark} case '$i' '$code; tail -n 1 out.$i | head -c {LINE}; echo; "
            + f"echo '{mark} err'; tail -c {KEEP} err.$i; echo; "
            + "i=$((i+1)); done")


def _collect(command: list, name: str, seconds: float, cap: int):
    """Runs the box and reads at most `cap` bytes of its output, for at most `seconds`.

    Returns (exit code, stdout, stderr, why), where `why` is None, "time" or "size"; on "time" and
    "size" the container is killed by name."""
    import selectors
    import time
    process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    chunks = {process.stdout: [], process.stderr: []}
    size, why = 0, None
    deadline = time.monotonic() + seconds
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        selector.register(process.stderr, selectors.EVENT_READ)
        while selector.get_map():
            left = deadline - time.monotonic()
            if left <= 0:
                why = "time"
                break
            for key, _ in selector.select(timeout=min(left, 1.0)):
                data = os.read(key.fd, 65536)
                if not data:
                    selector.unregister(key.fileobj)
                    continue
                chunks[key.fileobj].append(data)
                size += len(data)
                if size > cap:
                    why = "size"
                    break
            if why:
                break
    if why:
        subprocess.run([os.environ.get("TRAMA_DOCKER", "docker"), "kill", name], capture_output=True)
    try:
        code = process.wait(timeout=30)
    except subprocess.TimeoutExpired:
        process.kill()
        code = process.wait()
    process.stdout.close()
    process.stderr.close()
    text = lambda parts: b"".join(parts).decode("utf-8", errors="replace")  # noqa: E731
    return code, text(chunks[process.stdout]), text(chunks[process.stderr]), why


def run(task: dict, language: str, solution_text: str, cases: list) -> dict:
    """Builds and runs a candidate on `cases` (pairs of label and case) inside the box, and judges it.

    Returns {"built": bool, "build_output": str, "cases": [{"label", "verdict", "got", "stderr"}]}: the
    shape of drive.run_local. `got` is the value a `wrong` case got, written as the language writes it.
    A case is `crashed` when it was killed at the time limit, exited badly, or reported nothing."""
    work = Path(tempfile.mkdtemp(prefix="trama-box-"))
    try:
        if language == "python":
            (work / "solution.py").write_text(solution_text, encoding="utf-8")
            (work / "reporter.py").write_text(drive.python_reporter(task, cases), encoding="utf-8")
        else:
            (work / "main.rs").write_text(drive.rust_reporter(task, solution_text, cases), encoding="utf-8")
        os.chmod(work, 0o755)
        for f in work.iterdir():
            os.chmod(f, 0o644)
        mark = "@@" + secrets.token_hex(8)
        name = f"trama-box-{os.getpid()}-" + secrets.token_hex(8)
        image = BOX["images"][language]
        path = BOX["path"][language]
        command = [os.environ.get("TRAMA_DOCKER", "docker"), "run", "--rm", "--name", name,
                   "--network", "none", "--read-only",
                   "--tmpfs", f"/work:rw,exec,mode=1777,size={BOX['work_size']}",
                   "--tmpfs", f"/tmp:rw,exec,mode=1777,size={BOX['work_size']}",
                   "--memory", BOX["memory"], "--memory-swap", BOX["memory"], "--pids-limit", str(BOX["pids"]),
                   "--cpus", str(BOX["cpus"]), "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                   "--user", f"{os.getuid()}:{os.getgid()}", "-v", f"{work}:/src:ro", "-w", "/work",
                   image, "env", "-i", f"PATH={path}", "sh", "-c", _script(language, len(cases), mark)]
        seconds = BUILD_LIMIT + len(cases) * (LIMIT + 2) + 60
        cap = (len(cases) + 1) * (LINE + 2 * KEEP + 400)
        code, stdout, stderr, why = _collect(command, name, seconds, cap)
        if why:
            told = ("the box did not finish in time" if why == "time"
                    else "the box printed more than it may; it was stopped")
            return {"built": True, "build_output": "",
                    "cases": [{"label": label, "verdict": "crashed", "got": None, "stderr": told} for label, _ in cases]}
        if code != 0 and mark not in stdout:
            raise NoDocker(f"docker run failed ({code}): {stderr.strip()[:500]}")
        return _parse(stdout, mark, task, language, cases)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _parse(stdout: str, mark: str, task: dict, language: str, cases: list) -> dict:
    """The blocks the script printed. The first block of each case counts; any later copy is ignored."""
    result = {"built": True, "build_output": "", "cases": []}
    by_case = {}
    last = None
    for block in stdout.split(mark)[1:]:
        head, _, body = block.partition("\n")
        words = head.split()
        if words[:1] == ["build"] and len(words) == 2 and "build" not in result:
            result["built"] = words[1] == "0"
            result["build_output"] = body.strip("\n")
            result["build"] = True
        elif words[:1] == ["case"] and len(words) == 3 and words[1].isdigit() and words[2].isdigit():
            last = int(words[1])
            if last not in by_case:
                by_case[last] = {"code": int(words[2]), "out": body.strip("\n"), "err": ""}
            else:
                last = None
        elif words[:1] == ["err"] and last is not None:
            by_case[last]["err"] = body.strip("\n")
            last = None
    result.pop("build", None)
    if not result["built"]:
        return result
    for n, (label, case) in enumerate(cases):
        seen = by_case.get(n)
        verdict, got, err = "crashed", None, ""
        if seen is not None:
            err = seen["err"]
            if seen["code"] == 0:
                verdict, got = drive.judge(seen["out"], case, task, language)
            elif seen["code"] in (124, 137):
                lines = [line for line in err.split("\n") if line.strip() != "Killed"]
                err = "\n".join(lines + [f"killed at the time limit of {LIMIT} s"]).strip()
        result["cases"].append({"label": label, "verdict": verdict, "got": got, "stderr": err})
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
