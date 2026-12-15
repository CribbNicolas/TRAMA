#!/usr/bin/env python3
"""Repository checks that need no TRAMA implementation.

- spec/mcp/tools.json: valid tool definitions within the limits recorded in TRAMA-03.
- spec/mcp/results.schema.json: a valid JSON Schema whose references resolve.
- spec/mcp/server-instructions.txt: within the client limit, and its example parses.
- .agents/skills and .claude/skills hold the same files.
- Relative links in Markdown files point at files that exist.

Usage: python3 tools/check_repo.py [repo_root]      (needs: pip install -r tools/requirements.txt)
Token estimates are a separate script: tools/count_tokens.mjs.
Exit code: 0 if every check passes, 1 otherwise.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_examples  # noqa: E402

INSTRUCTIONS_LIMIT = 4096      # characters; client limit for server instructions
DESCRIPTION_LIMIT = 4096       # characters; client limit for a tool description loaded upfront
FULL_NAME_LIMIT = 128          # characters; mcp__<server>__<tool>
SERVER_NAME = "trama"
TOOL_ORDER = ["trama_find", "trama_view", "trama_put", "trama_run"]
NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,128}$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
SKIP_DIRS = {".git", "node_modules", ".trama", "_records"}

problems: list[str] = []


def problem(message: str):
    problems.append(message)
    print(f"FAIL {message}")


def check_tools(root: pathlib.Path):
    try:
        import jsonschema
    except ImportError:
        problem("jsonschema is not installed (pip install -r tools/requirements.txt)")
        return None
    path = root / "spec/mcp/tools.json"
    tools = json.loads(path.read_text(encoding="utf-8"))["tools"]
    names = [tool["name"] for tool in tools]
    if names != TOOL_ORDER:
        problem(f"tools.json: expected the tools {TOOL_ORDER} in that order, found {names}")
    for tool in tools:
        name = tool["name"]
        if not NAME_RE.match(name):
            problem(f"{name}: invalid tool name")
        if len(f"mcp__{SERVER_NAME}__{name}") > FULL_NAME_LIMIT:
            problem(f"{name}: full tool name is longer than {FULL_NAME_LIMIT} characters")
        if len(tool["description"]) > DESCRIPTION_LIMIT:
            problem(f"{name}: description is longer than {DESCRIPTION_LIMIT} characters")
        if "outputSchema" in tool:
            problem(f"{name}: results are compact text; no outputSchema (ADR-0007)")
        schema = tool["inputSchema"]
        if schema.get("type") != "object" or schema.get("additionalProperties") is not False:
            problem(f"{name}: inputSchema must be a closed object")
        if "anyOf" in schema or "oneOf" in schema:
            problem(f"{name}: root-level anyOf/oneOf is flattened by clients")
        try:
            jsonschema.Draft202012Validator.check_schema(schema)
        except jsonschema.SchemaError as exc:
            problem(f"{name}: inputSchema is not valid JSON Schema 2020-12: {exc.message}")
    results_path = root / "spec/mcp/results.schema.json"
    results = json.loads(results_path.read_text(encoding="utf-8"))
    try:
        jsonschema.Draft202012Validator.check_schema(results)
    except jsonschema.SchemaError as exc:
        problem(f"results.schema.json is not valid JSON Schema 2020-12: {exc.message}")
    defs = results.get("$defs", {})
    for name in TOOL_ORDER:
        if name not in defs:
            problem(f"results.schema.json: no result shape for {name}")
    for ref in re.findall(r'"\$ref":\s*"#/\$defs/([^"]+)"', results_path.read_text(encoding="utf-8")):
        if ref not in defs:
            problem(f"results.schema.json: unresolved reference {ref}")
    return tools


def check_stable_prefix(root: pathlib.Path):
    """What a model loads at start must be the same bytes on every request (ADR-0007, amendment 1).

    A provider's prompt cache matches a prefix exactly, so the tool list is kept in one canonical
    serialisation, and neither it nor the instructions may carry a date.
    """
    path = root / "spec/mcp/tools.json"
    raw = path.read_text(encoding="utf-8")
    canonical = json.dumps(json.loads(raw), indent=2, ensure_ascii=False) + "\n"
    if raw != canonical:
        problem("tools.json: not in canonical form (two-space indent, keys in file order, one final line break)")
    for name in ("spec/mcp/tools.json", "spec/mcp/server-instructions.txt"):
        dates = re.findall(r"\b20\d\d-\d\d-\d\d\b", (root / name).read_text(encoding="utf-8"))
        if dates:
            problem(f"{name}: carries a date ({dates[0]}); text loaded at start must not vary")


def check_instructions(root: pathlib.Path) -> str:
    text = (root / "spec/mcp/server-instructions.txt").read_text(encoding="utf-8")
    if len(text) > INSTRUCTIONS_LIMIT:
        problem(f"server-instructions.txt has {len(text)} characters; the limit is {INSTRUCTIONS_LIMIT}")
    start, end = "The syntax in one example:", "Rules that differ"
    if start in text and end in text:
        example = text.split(start, 1)[1].split(end, 1)[0]
        try:
            check_examples.parse(example)
        except check_examples.SyntaxProblem as exc:
            problem(f"server-instructions.txt example does not parse: {exc.line}:{exc.col} {exc.message}")
    else:
        problem("server-instructions.txt: example markers not found")
    return text


def check_skill_mirror(root: pathlib.Path):
    source, mirror = root / ".agents/skills", root / ".claude/skills"
    listing = {}
    for base in (source, mirror):
        listing[base] = {
            str(p.relative_to(base)): p.read_bytes() for p in sorted(base.rglob("*")) if p.is_file()
        } if base.exists() else {}
    if listing[source] != listing[mirror]:
        differing = sorted(
            name for name in set(listing[source]) | set(listing[mirror])
            if listing[source].get(name) != listing[mirror].get(name)
        )
        problem(f".agents/skills and .claude/skills differ: {', '.join(differing)}")


def check_links(root: pathlib.Path) -> int:
    count = 0
    for path in sorted(root.rglob("*.md")):
        if SKIP_DIRS.intersection(path.parts):
            continue
        in_fence = False
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for target in LINK_RE.findall(line):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                count += 1
                resolved = (path.parent / target.split("#", 1)[0]).resolve()
                if not resolved.exists():
                    problem(f"{path.relative_to(root)}:{number}: broken link {target}")
    return count


def main(argv: list[str]) -> int:
    root = pathlib.Path(argv[1] if len(argv) > 1 else ".").resolve()
    check_tools(root)
    check_stable_prefix(root)
    instructions = check_instructions(root)
    print(f"server instructions: {len(instructions)} of {INSTRUCTIONS_LIMIT} characters")
    check_skill_mirror(root)
    links = check_links(root)
    print(f"{links} relative links checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
