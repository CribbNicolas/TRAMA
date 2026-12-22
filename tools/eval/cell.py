"""One cell of a run (T-009): a task, a language and a sample, played as one conversation.

In TRAMA, step 2 only parses the file, there is no step 4, and `solved` is null (T-010).

1. The model gets the task's prose, the file to start from and the examples, and is asked for one file.
2. The file is run in the box on the examples only. If they all pass, the loop ends.
3. Otherwise the conversation goes on with what running them gave, cut to a bound, and a request for
   the whole file again; at most `attempts` answers.
4. Whatever the last answer holds is judged once on every case: the examples, the hidden vectors
   and any added vectors. That verdict is never shown to the model.

The program run on the examples is built from the examples alone, so that no message of a compiler
can quote a hidden value.
"""

import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import box  # noqa: E402
import drive  # noqa: E402
import shapes  # noqa: E402
import trama  # noqa: E402
from render import py_header, py_value, rs_header, rs_value  # noqa: E402
from tasklib import parse_type, records_of  # noqa: E402

PROMPTS = HERE.parents[1] / "docs" / "eval" / "prompts"
NAMES = {"python": "Python", "rust": "Rust", "trama": "TRAMA"}
FENCE = re.compile(r"```[^\n`]*\n(.*?)```", re.S)


VARIANTS = HERE.parents[1] / "docs" / "eval" / "variants" / "variants.json"


def variant_of(language: str) -> tuple:
    """(the language, its variant) of a language as a run names it: `python`, `python@low`, or two
    variants at once, `trama@typed+low` (T-027)."""
    base, _, name = language.partition("@")
    if not name:
        return base, {}
    known = json.loads(VARIANTS.read_text(encoding="utf-8"))
    parts = name.split("+")
    if base not in NAMES or any(p == "note" or p not in known or base not in known[p].get("languages", [base]) for p in parts):
        raise ValueError(f"no variant {language!r}: the variants are in docs/eval/variants/variants.json")
    return base, {k: v for p in parts for k, v in known[p].items() if k != "languages"}


def prompt_texts() -> dict:
    return {name: (PROMPTS / f"{name}.txt").read_text(encoding="utf-8") for name in ("system", "first", "correction")}


def prompt_hashes(languages=()) -> dict:
    texts = prompt_texts() | ({"reference": trama.reference()} if any(l.startswith("trama") for l in languages) else {})
    for name in languages:
        if "@" in name:   # what the variant says and the whole system text it makes
            base, variant = variant_of(name)
            texts[name] = json.dumps(variant, sort_keys=True) + system_text(base, variant)
    return {name: hashlib.sha256(text.encode()).hexdigest() for name, text in texts.items()}


SUFFIX = re.compile(r'"(?:\\.|[^"\\])*"|(\d)_(?:i64|f64)\b')


def plain(rust_literal: str) -> str:
    """A Rust literal without the `_i64` and `_f64` the driver needs: the signature gives the type."""
    return SUFFIX.sub(lambda m: m.group(1) if m.group(1) else m.group(0), rust_literal)


def example_lines(task: dict, language: str) -> str:
    if language == "trama":
        return trama.example_lines(task)
    if "interface" in task:
        return shapes.example_lines(task, language)
    function = task["function"]
    records = records_of(function)
    params = [(p["name"], parse_type(p["type"])) for p in function["params"]]
    result = parse_type(function["result"])
    lines = []
    for case in task["examples"]:
        if language == "python":
            call = f"{function['name']}(" + ", ".join(py_value(case["input"][n], t, records) for n, t in params) + ")"
            outcome = "raises `Failure`" if "fails" in case else f"returns `{py_value(case['expected'], result, records)}`"
        else:
            call = f"{function['name']}(" + ", ".join(plain(rs_value(case["input"][n], t, records)) for n, t in params) + ")"
            if "fails" in case:
                outcome = "returns `Err(_)`"
            else:
                value = plain(rs_value(case["expected"], result, records))
                outcome = f"returns `{'Ok(' + value + ')' if function['fails'] else value}`"
        lines.append(f"- `{call}` {outcome}")
    return "\n".join(lines)


def notes(task: dict) -> str:
    out = []
    if task["compare"].get("float_tolerance") is not None:
        out.append(f"Floats are compared with a relative tolerance of {task['compare']['float_tolerance']}.")
    if task["compare"].get("any_order"):
        out.append("The order of the elements of the returned list does not matter.")
    if "interface" in task:
        out += shapes.order_notes(task)
    return "".join(f"\n{line}\n" for line in out)


def system_text(language: str, variant=None) -> str:
    variant = variant or {}
    said = prompt_texts()["system"].format(language=NAMES[language])
    if "line" in variant:
        said = said.strip() + " " + variant["line"] + "\n"
    if "reference" in variant:
        reference = trama.reference(HERE.parents[1] / variant["reference"])
    else:
        reference = trama.reference() if language == "trama" else None
    return said if reference is None else said.strip() + "\n\n" + reference


def first_prompt(task: dict, language: str) -> str:
    if language == "trama":
        header = trama.header(task["function"])
    elif "interface" in task:
        header = shapes.header(task, language)
    else:
        header = py_header(task["function"]) if language == "python" else rs_header(task["function"])
    return prompt_texts()["first"].format(statement=task["prose"].strip(), language=NAMES[language], fence=language,
                                          header=header, examples=example_lines(task, language), notes=notes(task))


def correction_prompt(feedback: str, language: str, bound: dict) -> str:
    return prompt_texts()["correction"].format(feedback=cut(feedback, bound), language=NAMES[language])


def extract_code(answer: str):
    """The last complete fenced block of an answer, or None when it has none."""
    blocks = FENCE.findall(answer or "")
    return blocks[-1] if blocks else None


def cut(text: str, bound: dict) -> str:
    """At most `lines` lines and `chars` characters, with a last line saying how much was cut."""
    lines = text.split("\n")
    kept, size = [], 0
    for line in lines:
        if len(kept) == bound["lines"] or size + len(line) + 1 > bound["chars"]:
            break
        kept.append(line)
        size += len(line) + 1
    if len(kept) < len(lines):
        kept.append(f"[{len(lines) - len(kept)} more lines cut]")
    return "\n".join(kept)


def feedback(result: dict, language: str) -> str:
    """What running the examples gave, in plain lines, for the model."""
    if not result["built"] and language == "trama":
        return result.get("said", "The file does not parse:") + "\n" + result["build_output"].strip()
    if not result["built"]:
        return "The file does not build:\n" + result["build_output"].strip()
    lines, seen = ["Running the examples gave:"], {}
    for n, case in enumerate(result["cases"], 1):
        verdict, err, got = case["verdict"], case["stderr"].strip(), case.get("got")
        if verdict == "ok":
            lines.append(f"example {n}: ok")
        elif verdict == "wrong":
            lines.append(f"example {n}: wrong, got {got}" if got is not None else f"example {n}: wrong")
        elif verdict == "failed":
            lines.append(f"example {n}: failed: the declared failure came where a result was expected")
        else:
            lines.append(f"example {n}: crashed")
            if err:
                if err in seen:
                    lines.append(f"  (the same output as example {seen[err]})")
                else:
                    seen[err] = n
                    lines += ["  " + line for line in err.split("\n")]
    return "\n".join(lines)


NO_CODE = "The answer has no code block."


def play(provider, key: str, task: dict, language: str, settings: dict, record_call, talk=None) -> dict:
    """Plays one cell. `language` may name a variant; `talk`, when given, is the state of the conversation
    the cell goes on with, and is left as the cell leaves it. `record_call(attempt, sent_text, feedback, answer)` is called after every call.
    Returns the cell's verdict."""
    language, variant = variant_of(language)
    system = system_text(language, variant)
    prompt = first_prompt(task, language)
    examples = drive.cases_of(task)[:len(task["examples"])]
    state, code, attempts, no_code, passed, sent_feedback = dict(talk or {}, cell=key), None, 0, 0, False, None
    for attempt in range(1, settings["attempts"] + 1):
        answer, state = provider.call(settings["model"], variant.get("effort", settings["effort"]), system, prompt, state,
                                      settings["usage_mode"], settings["cost_mode"])
        attempts = attempt
        if talk is not None:
            talk.update(state)
        record_call(attempt, system + "\n\n" + prompt, sent_feedback, answer)
        code = extract_code(answer["text"])
        if code is None:
            no_code += 1
            said = NO_CODE
        else:
            if variant.get("judge") == "evaluator":
                result = trama.judge_running(code, task, len(examples), variant.get("typed", False), variant.get("trial"))
            else:
                result = trama.judge(code) if language == "trama" else box.run(task, language, code, examples)
            passed = result["built"] and all(c["verdict"] == "ok" for c in result["cases"])
            if passed:
                break
            said = feedback(result, language)
        if attempt < settings["attempts"]:
            prompt = correction_prompt(said, language, settings["feedback"])
            sent_feedback = prompt
    verdict = {"attempts": attempts, "passed_examples": passed, "no_code": no_code}
    if language == "trama":  # nothing executes it: whether the answer is right is not known
        verdict.update(solved=None, hidden=[], added=None)
        return verdict
    source = len(drive.source_cases(task))
    if code is None:
        verdict.update(solved=False, hidden=[], added=None)
        return verdict
    hidden = box.run(task, language, code, drive.cases_of(task))
    verdicts = [c["verdict"] for c in hidden["cases"]] if hidden["built"] else []
    verdict["solved"] = hidden["built"] and all(v == "ok" for v in verdicts[:source])
    verdict["hidden"] = verdicts
    extra = len(drive.cases_of(task)) - source
    verdict["added"] = [sum(v == "ok" for v in verdicts[source:]), extra] if extra else None
    return verdict
