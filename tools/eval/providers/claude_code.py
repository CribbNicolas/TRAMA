"""The provider that calls a model through Claude Code, under the plan it is logged in with (T-009).

Every call:
  - starts in a new, empty directory outside the repository, so that no CLAUDE.md, skill or file of
    the project is loaded and nothing of the tasks can be read;
  - runs `claude -p` with no tools (`--tools ""`), no servers (`--strict-mcp-config`), one turn, the
    system text replaced (`--system-prompt`), and `--safe-mode`, which leaves out every customisation
    of the machine (the user's CLAUDE.md, skills, plugins, hooks, servers, commands, agents) while
    the login, the model and the built-in parts work as usual;
  - passes the prompt on standard input, and continues a conversation with `--resume <session id>`;
  - keeps the object Claude Code returns, as it came.

The flags were read in `claude --help` of version 2.1.348 and at code.claude.com/docs/en/headless and
/cli-reference. `--bare` is not used: it does not read the plan's login.
"""
import json
import shutil
import subprocess
import tempfile
import time

TIMEOUT = 900


class ProviderError(Exception):
    pass


def version() -> str:
    done = subprocess.run(["claude", "--version"], capture_output=True, text=True)
    return done.stdout.strip()


def _cumulative(raw: dict) -> dict:
    usage = raw.get("usage") or {}
    return {"input": usage.get("input_tokens", 0), "cache_write": usage.get("cache_creation_input_tokens", 0),
            "cache_read": usage.get("cache_read_input_tokens", 0), "output": usage.get("output_tokens", 0),
            "cost_usd": raw.get("total_cost_usd", 0.0)}


def call(model, effort, system, prompt, state, usage_mode="per call"):
    command = ["claude", "-p", "--safe-mode", "--output-format", "json", "--model", model, "--effort", effort,
               "--tools", "", "--strict-mcp-config", "--max-turns", "1", "--system-prompt", system]
    if state.get("session"):
        command += ["--resume", state["session"]]
    empty = tempfile.mkdtemp(prefix="trama-call-")
    started = time.monotonic()
    try:
        done = subprocess.run(command, input=prompt, capture_output=True, text=True, cwd=empty, timeout=TIMEOUT)
    except subprocess.TimeoutExpired as error:
        raise ProviderError(f"no answer in {TIMEOUT} s") from error
    finally:
        shutil.rmtree(empty, ignore_errors=True)
    seconds = round(time.monotonic() - started, 1)
    try:
        raw = json.loads(done.stdout)
    except json.JSONDecodeError as error:
        raise ProviderError(f"not JSON (exit {done.returncode}): {done.stdout[:300]} {done.stderr[:300]}") from error
    if done.returncode != 0 or raw.get("is_error"):
        raise ProviderError(f"the call failed (exit {done.returncode}): {str(raw.get('result'))[:300]}")
    total = _cumulative(raw)
    if usage_mode == "running total" and state.get("total"):
        usage = {k: round(total[k] - state["total"][k], 6) for k in total}
    else:
        usage = dict(total)
    # The cost is documented as the conversation's running total whatever the usage does.
    usage["cost_usd"] = round(total["cost_usd"] - state.get("total", {}).get("cost_usd", 0.0), 6)
    models = list((raw.get("modelUsage") or {}).keys())
    answer = {"text": raw.get("result") or "", "usage": usage, "model": ",".join(models) or model,
              "seconds": seconds, "raw": raw}
    return answer, dict(state, session=raw.get("session_id"), total=total)
