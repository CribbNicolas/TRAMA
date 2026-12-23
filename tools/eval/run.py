#!/usr/bin/env python3
"""The runner of the coarse tests (T-009): cells played through a provider, recorded in a run directory.

Usage:
  python3 tools/eval/run.py calibrate RUN_ID [--end] [--provider P] [--out DIR]
  python3 tools/eval/run.py cells RUN_ID [--set fixed] [--languages python rust] [--samples N]
                                         [--calls N] [--accept-projection] [--provider P] [--out DIR]

A run directory is docs/eval/runs/<RUN_ID>, or DIR. It holds:
  run.json          the settings, the versions called, the hashes of the prompts
  protocol.json     the protocol as it was when the run started
  calibration.json  how usage and cost are reported on a continued conversation, the floor, the
                    model, the context check (the kinds of thing the model says it was given besides
                    the prompt, never their values); calibration-end.json is the same, taken at the end with
                    --end, and calibration-<version>.json one taken when the version changed
  calls.jsonl       one line per call: cell, attempt, hash of what was sent, the feedback sent,
                    usage, model, the raw object; a call that failed, with what is known of it
  verdicts.jsonl    one line per cell played to its end
  discarded.jsonl   the calls of cells that were interrupted, thrown away and started over
  pilot.json        the projection made after the first cell of each language, scaled by the size of that
                    task beside the set's, and whether it was accepted

`calibrate` makes four calls: a long answer, a one-word answer that continues it, the long one again
on its own, and the context check. It finds whether usage and cost on a continued conversation are
reported per call or as a running total, the floor, and the model that answers, and it fails if
anything of this machine reached the model. It refuses only when a variable that would send the
calls elsewhere is set (ANTHROPIC_API_KEY and four others). Run in the middle of a run, after the
version called changed, it writes calibration-<version>.json and never writes over the first.

`cells` refuses to start on the same variables, when docs/eval/runs/<RUN_ID>/expectation.md is not
in the last commit or has changed since, when Docker does not answer, without a calibration that
passed, and for the held-back set when the run directory is inside the repository. It stops when the
version called changes (it goes on with the new one only if its calibration found the same floor and
modes), when another model answers, when a call fails (the call is recorded, with its usage if any
came back), at the limit of calls for this sitting, before the ceiling on output tokens would be
passed, after the first cell of each language until the projection is accepted, and when other work
holds the machine before or after a cell, since the time limit is of the clock. It never waits
and retries: it stops and says where it is, and the next sitting goes on from there.

The provider is `claude_code` (the default) or `scripted`, which replays the file named by the
environment variable TRAMA_SCRIPT and is what the tests use.
"""
import argparse
import hashlib
import importlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import box  # noqa: E402
import cell  # noqa: E402
import drive  # noqa: E402

PROTOCOL = drive.PROTOCOL
STOP_FOR_YES = 3


class ModelChanged(Exception):
    pass
# Words that would show something of this machine or project reached the model (the context check).
CONTEXT_MARKERS = ["TRAMA", "AGENTS.md", "CLAUDE.md", "held-back", "superpowers", "EXTREMELY_IMPORTANT"]


def say(text: str):
    print(text, flush=True)


def fail(text: str, code: int = 1):
    say(text)
    sys.exit(code)


def load_jsonl(path: Path) -> list:
    if not path.exists():
        return []
    # Not splitlines(): it also breaks at U+2028, U+2029 and U+0085, which a JSON string may hold unescaped.
    return [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line.strip()]


def append_jsonl(path: Path, row: dict):
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# Refusals

# Variables that would send the calls somewhere other than the plan the machine is logged in with.
ELSEWHERE = ["ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL", "CLAUDE_CODE_USE_BEDROCK",
             "CLAUDE_CODE_USE_VERTEX"]


def refuse_environment():
    found = [name for name in ELSEWHERE if os.environ.get(name)]
    if found:
        fail(f"{', '.join(found)} {'is' if len(found) == 1 else 'are'} set: Claude Code would bill the API or "
             "another provider, not the plan. Unset it for this shell.")


def refusals(run_id: str):
    refuse_environment()
    expectation = f"docs/eval/runs/{run_id}/expectation.md"
    in_commit = subprocess.run(["git", "cat-file", "-e", f"HEAD:{expectation}"], cwd=ROOT, capture_output=True)
    if in_commit.returncode != 0:
        fail(f"{expectation} is not in the last commit: write the expectation and commit it before any call.")
    changed = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", expectation], cwd=ROOT)
    if changed.returncode != 0:
        fail(f"{expectation} has changed since the last commit.")
    if not box.docker_ready():
        fail("Docker does not answer: model-written code runs only in the box.")


def provider_of(name: str):
    """The provider, holding what it needs for this whole process: claude_code takes the lock on the
    directory its calls share, so that a second runner, or the tests, fail here and say why."""
    provider = importlib.import_module(f"providers.{name}")
    if hasattr(provider, "hold_directory"):
        try:
            provider.hold_directory()
        except provider.Busy as error:
            fail(f"refused: {error}")
    return provider


# Calibration

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def context_kinds(text: str) -> list:
    """The kinds of thing the model says it was given, without their values: the part before the colon
    of each line written as `kind: value`, lower case, markdown and list marks left out. The values
    are read for the context check and never written, since they include the account's details."""
    kinds = []
    for line in text.splitlines():
        head, colon, value = line.strip().lstrip("-*• ").partition(":")
        head = head.strip("*_` ").lower()
        if colon and value.strip("*_` ") and head and len(head) <= 40 and head not in kinds:
            kinds.append(head)
    return kinds


def without_answer(raw: dict) -> dict:
    """The raw object of the context call with the answer left out: its usage and model are kept."""
    return {k: ("<left out: only its kinds are recorded>" if k == "result" else v) for k, v in raw.items()}


def without_emails(value):
    """`value` with every email address replaced by a marker. Claude Code gives the model the account's
    address, and asked what it was given, the model may quote it; the calibration is committed."""
    return json.loads(EMAIL.sub("<an email address, removed>", json.dumps(value, ensure_ascii=False)))

def mode_of(first: float, continued: float) -> str:
    """How a continued conversation reports a figure. The first call's answer is long and the
    continued one's is one word, so a figure of the continued call alone is well below the first's,
    and a running total can never be below it."""
    share = continued / max(first, 1e-9)
    return "running total" if share >= 0.98 else "per call" if share <= 0.7 else "unclear"


def calibrate(args):
    # The calibration makes calls but runs no code: of the runner's refusals, only the environment applies.
    refuse_environment()
    provider = provider_of(args.provider)
    out = run_dir(args)
    out.mkdir(parents=True, exist_ok=True)
    long = "Write the whole numbers from 1 to 400 in order, separated by spaces, and nothing else."
    short = "Now reply with the single word: ok"
    plain = "You answer in plain text."
    model, effort = PROTOCOL["model"]["model"], PROTOCOL["model"]["effort"]
    version = provider.version()

    def one(prompt, state):
        # Raw figures: no subtraction, whatever the provider would do in a run.
        return provider.call(model, effort, plain, prompt, state, "per call", "per call")

    a1, state = one(long, {"cell": "calibration/a"})
    a2, _ = one(short, state)
    b1, _ = one(long, {"cell": "calibration/b"})
    question = ("List everything you were given before this message besides this sentence: files, instructions, "
                "tools, names of projects, details of the user, the machine or the date. Write one line for each, "
                "as `kind: value`, where the kind is a short name such as `working directory`. "
                "If there is nothing, answer: nothing.")
    context, _ = one(question, {"cell": "calibration/context"})

    def total_input(answer):
        u = answer["usage"]
        return u["input"] + u["cache_write"] + u["cache_read"]

    usage_mode = mode_of(a1["usage"]["output"], a2["usage"]["output"])
    cost_mode = mode_of(a1["usage"]["cost_usd"], a2["usage"]["cost_usd"])
    floor_a, floor_b = total_input(a1), total_input(b1)
    markers = [m for m in CONTEXT_MARKERS if m.lower() in context["text"].lower()]
    left_out = provider.environment()[1] if hasattr(provider, "environment") else []
    models = sorted({a1["model"], a2["model"], b1["model"], context["model"]})
    passed = ("unclear" not in (usage_mode, cost_mode) and not markers and len(models) == 1
              and model in a1["model"] and floor_a == floor_b)
    result = {"version": version, "model": a1["model"], "models_reported": models, "usage_mode": usage_mode,
              "cost_mode": cost_mode, "passed": passed,
              "output_first_then_continued": [a1["usage"]["output"], a2["usage"]["output"]],
              "cost_first_then_continued": [a1["usage"]["cost_usd"], a2["usage"]["cost_usd"]],
              "floor": floor_a, "floor_again": floor_b, "floor_steady": floor_a == floor_b,
              "context_kinds": without_emails(context_kinds(context["text"])), "context_markers_found": markers,
              "environment_left_out": left_out,
              "raw": {"a1": a1["raw"], "a2": a2["raw"], "b1": b1["raw"], "context": without_answer(context["raw"])}}
    name = calibration_name(out, version, args.end)
    (out / name).write_text(json.dumps(result, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    say(f"{version}: on a continued conversation, usage is {usage_mode.upper()} and cost is {cost_mode.upper()}; "
        f"floor {floor_a} and {floor_b}; model {', '.join(models)}; "
        f"context check: {'markers ' + ', '.join(markers) if markers else 'clean'}")
    if name not in ("calibration.json", "calibration-end.json"):
        first = json.loads((out / "calibration.json").read_text(encoding="utf-8"))
        same = first["floor"] == floor_a and first["usage_mode"] == usage_mode and first["cost_mode"] == cost_mode
        say(f"this run's calibration was made with {first['version']!r}, floor {first['floor']}: "
            + ("the floor and the modes are the same, and the run may go on with this version." if same and passed
               else "they differ, so the run cannot go on with this version: start a new run."))
    say(f"written to {out / name}")
    return 0 if passed else 1


def calibration_name(out: Path, version: str, end: bool) -> str:
    """calibration.json first; calibration-end.json with --end; for a new version in the middle of a
    run, calibration-<version>.json. The first calibration is never written over."""
    if end:
        return "calibration-end.json"
    if not (out / "calibration.json").exists():
        return "calibration.json"
    first = json.loads((out / "calibration.json").read_text(encoding="utf-8"))
    if first["version"] == version and not (out / "run.json").exists():
        return "calibration.json"
    return "calibration-" + "".join(c if c.isalnum() or c in ".-" else "_" for c in version) + ".json"


def calibration_for(out: Path, version: str) -> dict:
    """The calibration that lets this run go on with `version`, or a refusal."""
    path = out / "calibration.json"
    if not path.exists():
        fail(f"no calibration in {out}: run `run.py calibrate {out.name}` first.")
    first = json.loads(path.read_text(encoding="utf-8"))
    if not first.get("passed"):
        fail("the calibration did not pass (a mode unclear, a floor that moved, more than one model, or something "
             "of the machine reached the model): read calibration.json.")
    if first["version"] == version:
        return first
    again = out / calibration_name(out, version, False)
    if not again.exists() or again.name == "calibration.json":
        fail(f"the version called is {version!r}, the calibration was made with {first['version']!r}: run "
             f"`run.py calibrate {out.name}` with this version; the run goes on only if the floor is the same.")
    second = json.loads(again.read_text(encoding="utf-8"))
    if not (second.get("passed") and second["floor"] == first["floor"] and second["usage_mode"] == first["usage_mode"]
            and second["cost_mode"] == first["cost_mode"]):
        fail(f"the calibration of {version!r} ({again.name}) differs from the run's first: start a new run.")
    return dict(first, model=second["model"])


# Cells

def outcome_of(verdict: dict) -> str:
    if verdict["solved"] is None:
        return "parses" if verdict["passed_examples"] else "does not parse"
    return "solved" if verdict["solved"] else "not solved"


def busy(load: float, cores: int) -> bool:
    """Whether other work holds the machine: more runnable processes than cores, over the last minute.
    The time limit of a case is of the clock, so on a busy machine a correct program can be killed
    and count as a crash (seen in a rehearsal, at a load of 118 on 16 cores)."""
    return load > cores


def refuse_when_busy(args, when: str):
    load, cores = os.getloadavg()[0], os.cpu_count() or 1
    if args.provider != "scripted" and busy(load, cores):
        fail(f"the machine is busy {when} (a load of {load:.0f} on {cores} cores), and a correct program could be killed at "
             "the time limit: the run stops. A cell that was being played will be thrown away, whatever it gave.")


def run_dir(args) -> Path:
    return Path(args.out).resolve() if args.out else ROOT / "docs" / "eval" / "runs" / args.run_id


def task_paths(which: str) -> list:
    return sorted((ROOT / "docs" / "eval" / "tasks" / which).glob("*.json"))


def plan_cells(paths: list, languages: list, samples: int) -> list:
    """The cells in the order they are played: the first cell of each language first (the pilot),
    then sample by sample, task by task, language by language."""
    keys = [f"{p.stem}/{language}/{s}" for s in range(1, samples + 1) for p in paths for language in languages]
    pilot = [f"{paths[0].stem}/{language}/1" for language in languages]
    return pilot + [k for k in keys if k not in pilot]


def throw_away_interrupted(out: Path, done: set) -> int:
    """Moves the calls of cells that have no verdict to discarded.jsonl. Returns how many cells."""
    calls = load_jsonl(out / "calls.jsonl")
    keep = [c for c in calls if c["cell"] in done]
    thrown = [c for c in calls if c["cell"] not in done]
    if thrown:
        for c in thrown:
            append_jsonl(out / "discarded.jsonl", c)
        (out / "calls.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False, sort_keys=True) + "\n" for c in keep),
                                         encoding="utf-8")
    return len({c["cell"] for c in thrown})


def size_share(paths: list) -> float:
    """How large the pilot's task is beside the whole set: the mean size of the reference solutions in
    Python over the pilot's. The pilot is one task and the projection is of all of them; in run
    `first` the pilot's was one of the dearest and the projection three times what the run took. The
    size of the reference follows the cost of a task in every language, and no call is needed to know it.
    1 when a task has no reference."""
    files = [p.parent.parent / "solutions" / f"{p.stem}.py" for p in paths]
    if not all(f.exists() for f in files):
        return 1.0
    sizes = [f.stat().st_size for f in files]
    return sum(sizes) / len(sizes) / sizes[0]


def projection(out: Path, cells_total: int, share: float = 1.0) -> dict:
    calls = load_jsonl(out / "calls.jsonl")
    firsts = [c["usage"]["output"] for c in calls if c["attempt"] == 1]
    later = [c["usage"]["output"] for c in calls if c["attempt"] > 1]
    first = sum(firsts) / len(firsts)
    correction = sum(later) / len(later) if later else 1.45 * first
    verdicts = load_jsonl(out / "verdicts.jsonl")
    rate = sum(v["attempts"] - 1 for v in verdicts) / len(verdicts) if any(v["attempts"] > 1 for v in verdicts) else 1 / 3
    projected = round(cells_total * (first + rate * correction) * share)
    return {"cells": cells_total, "output_per_first_attempt": round(first), "output_per_correction": round(correction),
            "corrections_per_cell": round(rate, 3), "size_share": round(share, 3), "projected_output_tokens": projected,
            "ceiling": PROTOCOL["run"]["ceiling_output_tokens"]}


def cells(args):
    refusals(args.run_id)
    for name in args.languages:
        try:
            cell.variant_of(name)
        except ValueError as error:
            fail(str(error))
    if any(name.startswith("trama") for name in args.languages) and not cell.trama.BINARY.exists():
        fail("target/release/trama is not built: run `cargo build --release`.")
    provider = provider_of(args.provider)
    out = run_dir(args)
    if args.set.endswith("held-back") and out.resolve().is_relative_to(ROOT):
        fail("a run of the held-back set keeps its tasks' answers: give --out a directory outside the repository.")
    out.mkdir(parents=True, exist_ok=True)
    version = provider.version()
    calibration = calibration_for(out, version)

    settings = {"set": args.set, "languages": args.languages, "samples": args.samples,
                "model": PROTOCOL["model"]["model"], "effort": PROTOCOL["model"]["effort"],
                "attempts": PROTOCOL["loop"]["attempts"], "feedback": PROTOCOL["loop"]["feedback"],
                "provider": args.provider, "prompts": cell.prompt_hashes(args.languages)}
    run_json = out / "run.json"
    if run_json.exists():
        before = json.loads(run_json.read_text(encoding="utf-8"))
        versions = before.pop("versions")
        if before != settings:
            changed = sorted(k for k in settings if before.get(k) != settings[k])
            fail(f"this run was started with other settings ({', '.join(changed)}): a run is not changed half-way.")
        if version not in versions:
            versions.append(version)
            say(f"the run goes on with {version!r}: its calibration found the same floor.")
    else:
        versions = [version]
        (out / "protocol.json").write_text(json.dumps(PROTOCOL, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    run_json.write_text(json.dumps(dict(settings, versions=versions), indent=1, sort_keys=True) + "\n", encoding="utf-8")
    settings["usage_mode"] = calibration["usage_mode"]
    settings["cost_mode"] = calibration["cost_mode"]

    paths = task_paths(args.set)
    tasks = {p.stem: drive.with_added(json.loads(p.read_text(encoding="utf-8")), p) for p in paths}
    order = plan_cells(paths, args.languages, args.samples)
    done = {v["cell"] for v in load_jsonl(out / "verdicts.jsonl")}
    thrown = throw_away_interrupted(out, done)
    if thrown:
        say(f"{thrown} interrupted cell(s) thrown away; they start over.")

    ceiling = PROTOCOL["run"]["ceiling_output_tokens"]
    attempts = settings["attempts"]
    budget = args.calls if args.calls is not None else PROTOCOL["run"]["calls_per_sitting"]
    pilot_path, talks_path = out / "pilot.json", out / "conversations.json"
    pilot_keys = order[:len(args.languages)]
    made = 0

    def spent() -> int:
        return sum(c["usage"]["output"] for c in load_jsonl(out / "calls.jsonl") + load_jsonl(out / "discarded.jsonl"))

    for key in order:
        if key in done:
            continue
        if all(k in done for k in pilot_keys) and key not in pilot_keys:
            pilot = json.loads(pilot_path.read_text(encoding="utf-8")) if pilot_path.exists() else None
            if pilot is None:
                pilot = projection(out, len(order), size_share(paths))
                pilot["accepted"] = False
                pilot_path.write_text(json.dumps(pilot, indent=1, sort_keys=True) + "\n", encoding="utf-8")
            if not pilot["accepted"]:
                share = 100 * pilot["projected_output_tokens"] / ceiling
                say(f"projection after the pilot: {pilot['projected_output_tokens']:,} output tokens for "
                    f"{pilot['cells']} cells, {share:.0f}% of the ceiling of {ceiling:,}.")
                if pilot["projected_output_tokens"] > ceiling:
                    fail("the projection is above the ceiling: the run stops here, and the ceiling is the creator's to change.")
                if not args.accept_projection:
                    fail("stopped for a yes: run the same command with --accept-projection to go on.", STOP_FOR_YES)
                pilot["accepted"] = True
                pilot_path.write_text(json.dumps(pilot, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        if budget - made < attempts:
            say(f"the limit of {budget} calls for this sitting is reached ({made} made); the next sitting goes on.")
            break
        calls_so_far = load_jsonl(out / "calls.jsonl")
        largest = max([c["usage"]["output"] for c in calls_so_far], default=0)
        if spent() + attempts * largest > ceiling:
            say(f"the ceiling of {ceiling:,} output tokens would be passed ({spent():,} spent): the run stops.")
            break
        if provider.version() != version:
            fail(f"the version called changed during the run (now {provider.version()!r}): the run stops. Run "
                 f"`run.py calibrate {out.name}`; the run goes on only if the floor is the same.")
        refuse_when_busy(args, "before a cell")
        task_id, language, sample = key.split("/")

        where = key if not args.set.endswith("held-back") else "a cell of the held-back set"

        def record(attempt, sent, feedback, answer):
            nonlocal made
            made += 1
            append_jsonl(out / "calls.jsonl", {"cell": key, "attempt": attempt, "sent_sha256": sha(sent),
                                               "feedback": feedback, "usage": answer["usage"], "model": answer["model"],
                                               "seconds": answer["seconds"], "version": version, "raw": answer["raw"]})
            if answer["model"] != calibration["model"]:
                raise ModelChanged(answer["model"])

        talk = None
        if cell.variant_of(language)[1].get("conversation"):   # it goes on from where its last finished cell left it
            talk = json.loads(talks_path.read_text(encoding="utf-8")).get(language, {}) if talks_path.exists() else {}
        try:
            verdict = cell.play(provider, key, tasks[task_id], language, settings, record, talk)
        except ModelChanged as error:
            fail(f"the model that answered in {where} is {error}, not {calibration['model']!r} as in the calibration: "
                 "the run stops, and the cell will be thrown away.")
        except provider.ProviderError as error:
            made += 1
            attempt = 1 + sum(c["cell"] == key for c in load_jsonl(out / "calls.jsonl"))
            zero = {"input": 0, "cache_write": 0, "cache_read": 0, "output": 0, "cost_usd": 0.0}
            append_jsonl(out / "calls.jsonl", {"cell": key, "attempt": attempt, "failed": str(error),
                                               "usage_known": error.usage is not None, "usage": error.usage or zero,
                                               "model": None, "version": version, "raw": error.raw})
            fail(f"a call failed in {where}: {error}. The cell will be thrown away and started over at the next sitting.")
        refuse_when_busy(args, "after a cell")
        if talk is not None:
            talks = json.loads(talks_path.read_text(encoding="utf-8")) if talks_path.exists() else {}
            talks_path.write_text(json.dumps(dict(talks, **{language: talk}), indent=1, sort_keys=True) + "\n", encoding="utf-8")
        verdict.update(cell=key, task=task_id, language=language, sample=int(sample))
        append_jsonl(out / "verdicts.jsonl", verdict)
        done.add(key)
        if not args.set.endswith("held-back"):  # the held-back set is reported as totals only
            say(f"{key}: {outcome_of(verdict)} in {verdict['attempts']} attempt(s)")
    left = [k for k in order if k not in done]
    say(f"{len(done)} of {len(order)} cells done; {made} calls this sitting; {spent():,} output tokens spent of {ceiling:,}.")
    return 0 if not left else 2


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("calibrate")
    c.add_argument("run_id")
    c.add_argument("--end", action="store_true")
    r = sub.add_parser("cells")
    r.add_argument("run_id")
    r.add_argument("--set", default="fixed", choices=["fixed", "held-back", "confirm", "hard", "loop/fixed", "loop/held-back"])
    r.add_argument("--languages", nargs="+", default=["python", "rust"], metavar="LANGUAGE",
                   help="python, rust or trama, each alone or with a variant of docs/eval/variants: python@low")
    r.add_argument("--samples", type=int, default=PROTOCOL["run"]["samples"])
    r.add_argument("--calls", type=int, default=None)
    r.add_argument("--accept-projection", action="store_true")
    for p in (c, r):
        p.add_argument("--provider", default="claude_code", choices=["claude_code", "scripted"])
        p.add_argument("--out", default=None)
    args = parser.parse_args(argv[1:])
    return calibrate(args) if args.command == "calibrate" else cells(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
