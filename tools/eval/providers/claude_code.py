"""The provider that calls a model through Claude Code, under the plan it is logged in with (T-009).

Every call:
  - starts in a new, empty directory outside the repository, so that no CLAUDE.md, skill or file of
    the project is loaded and nothing of the tasks can be read. Its path is the same for every call
    and names nothing (`_empty_directory`), since Claude Code shows it to the model;
  - runs `claude -p` with no tools (`--tools ""`), no servers (`--strict-mcp-config`), one turn, the
    system text replaced (`--system-prompt`), and `--safe-mode`, which leaves out every customisation
    of the machine (the user's CLAUDE.md, skills, plugins, hooks, servers, commands, agents) while
    the login, the model and the built-in parts work as usual;
  - passes the prompt on standard input, and continues a conversation with `--resume <session id>`;
  - keeps the object Claude Code returns, as it came.

The child gets the caller's environment without what would change what is measured or say where it
was started from: every variable whose name starts with CLAUDE or ANTHROPIC_, DISABLE_ or MCP_, and
MAX_THINKING_TOKENS, except CLAUDE_CONFIG_DIR and CLAUDE_CODE_OAUTH_TOKEN, which hold the login. The
runner refuses to start at all when a variable that would send the calls elsewhere is set.

The flags were read in `claude --help` of version 2.1.348 and at code.claude.com/docs/en/headless and
/cli-reference. `--bare` is not used: it does not read the plan's login.
"""
import fcntl
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from providers import per_call

TIMEOUT = 900
REPOSITORY = Path(__file__).resolve().parents[3]
KEPT = {"CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN"}
LEFT_OUT = ("CLAUDE", "ANTHROPIC_", "DISABLE_", "MCP_", "MAX_THINKING_TOKENS")
CALL_DIRECTORY = "call"
_held = None  # the open lock file, once this process holds the directory


class Busy(Exception):
    """Another process is calling the model through the same directory."""


class ProviderError(Exception):
    """A call that failed. `usage` and `raw` are what is known of it: None when nothing came back."""

    def __init__(self, message, usage=None, raw=None):
        super().__init__(message)
        self.usage, self.raw = usage, raw


def environment() -> dict:
    """The child's environment, and the names left out of it."""
    left = sorted(k for k in os.environ if k.startswith(LEFT_OUT) and k not in KEPT)
    return {k: v for k, v in os.environ.items() if k not in left}, left


def version() -> str:
    done = subprocess.run(["claude", "--version"], capture_output=True, text=True)
    return done.stdout.strip()


def _cumulative(raw: dict) -> dict:
    usage = raw.get("usage") or {}
    return {"input": usage.get("input_tokens", 0), "cache_write": usage.get("cache_creation_input_tokens", 0),
            "cache_read": usage.get("cache_read_input_tokens", 0), "output": usage.get("output_tokens", 0),
            "cost_usd": raw.get("total_cost_usd", 0.0)}


def hold_directory():
    """Take the lock on the directory of the calls for the rest of this process, or raise Busy.

    Every call starts in the same directory, removed and made again, so two processes calling at
    once would remove each other's. The runner takes the lock when it starts; a call takes it too,
    for any other caller. Holding it again is free."""
    global _held
    if _held:
        return
    path = Path(tempfile.gettempdir()) / (CALL_DIRECTORY + ".lock")
    lock = open(path, "a+", encoding="utf-8")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.seek(0)
        holder = lock.read().strip() or "a process"
        lock.close()
        raise Busy(f"{holder} is already calling the model through {path.with_suffix('')}; calls share that "
                   "directory, so only one process may call at a time. Wait for it to end, or stop it.") from None
    lock.seek(0)
    lock.truncate()
    lock.write(f"process {os.getpid()}")
    lock.flush()
    _held = lock


def _empty_directory() -> Path:
    """A new, empty directory for one call, at a path that is the same for every call.

    Claude Code shows the model its working directory. A name made at random would tell the model
    nothing useful but would change the floor by a token or two from one call to the next, and a
    name that says where it comes from (the calibration first found `trama-call-…`) tells the model
    the project. So the name is fixed and says nothing: `call`, in the system's directory for
    temporary files, removed and made again before each call. Calls are made one at a time."""
    try:
        hold_directory()
    except Busy as error:
        raise ProviderError(str(error)) from None
    empty = Path(tempfile.gettempdir()) / CALL_DIRECTORY
    if empty.resolve().is_relative_to(REPOSITORY):
        raise ProviderError(f"the directory for the call, {empty}, is inside the repository: set TMPDIR elsewhere")
    if empty.is_symlink() or empty.is_file():
        empty.unlink()
    elif empty.exists():
        shutil.rmtree(empty)
    empty.mkdir(mode=0o700)
    return empty


def call(model, effort, system, prompt, state, usage_mode="per call", cost_mode="running total"):
    command = ["claude", "-p", "--safe-mode", "--output-format", "json", "--model", model, "--effort", effort,
               "--tools", "", "--strict-mcp-config", "--max-turns", "1", "--system-prompt", system]
    if state.get("session"):
        command += ["--resume", state["session"]]
    empty = _empty_directory()
    env, _ = environment()
    started = time.monotonic()
    try:
        done = subprocess.run(command, input=prompt, capture_output=True, text=True, cwd=empty, env=env, timeout=TIMEOUT)
    except subprocess.TimeoutExpired as error:
        raise ProviderError(f"no answer in {TIMEOUT} s") from error
    finally:
        shutil.rmtree(empty, ignore_errors=True)
    seconds = round(time.monotonic() - started, 1)
    try:
        raw = json.loads(done.stdout)
        raw.pop("credential_expires_at", None)   # about the login, not the call; runs are public
    except json.JSONDecodeError as error:
        raise ProviderError(f"not JSON (exit {done.returncode}): {done.stdout[:300]} {done.stderr[:300]}") from error
    total = _cumulative(raw)
    usage = per_call(total, state, usage_mode, cost_mode)
    if done.returncode != 0 or raw.get("is_error"):
        raise ProviderError(f"the call failed (exit {done.returncode}): {str(raw.get('result'))[:300]}", usage, raw)
    models = sorted((raw.get("modelUsage") or {}).keys())
    answer = {"text": raw.get("result") or "", "usage": usage, "model": ",".join(models) or model,
              "seconds": seconds, "raw": raw}
    return answer, dict(state, session=raw.get("session_id"), total=total)
