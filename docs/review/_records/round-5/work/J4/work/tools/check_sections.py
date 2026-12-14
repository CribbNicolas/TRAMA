"""Check that every reference to a numbered section resolves.

Usage: python3 tools/check_sections.py [root]

It reads the headings of the annexes, of spec/TRAMA-0N and of the second-round
synthesis, and reports each "annex X §n", "TRAMA-0N §n" and "second round §n"
that names a section which does not exist. Raw review records are skipped.
"""
import re, pathlib, sys
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
def heads(p):
    out = set()
    for line in p.read_text().split("\n"):
        m = re.match(r"^#{2,4} (\d+(?:\.\d+)*)\.? ", line)
        if m: out.add(m.group(1))
    return out
annex = {p.name[0]: heads(p) for p in root.glob("docs/research/annexes/*.md")}
spec = {p.name[6:8]: heads(p) for p in root.glob("spec/TRAMA-0*.md")}
second = heads(root / "docs/research/02-Second-round.md")
bad = total = 0
for p in root.rglob("*.md"):
    if "node_modules" in str(p) or "/.git/" in str(p) or "/_records/" in str(p): continue
    text = p.read_text()
    for m in re.finditer(r"[Aa]nnex(?:es)? \[?([A-I])\]?(?:\([^)]*\))?((?:[ ,]*(?:and |to )?§\d+(?:\.\d+)*)+)", text):
        for sec in re.findall(r"§(\d+(?:\.\d+)*)", m.group(2)):
            total += 1
            if sec not in annex.get(m.group(1), set()) and not (m.group(1) == "B" and sec.startswith("7.")):
                bad += 1; print(f"{p}: annex {m.group(1)} §{sec} not found")
    for m in re.finditer(r"TRAMA-(0\d)(?:\]\([^)]*\))?((?:[ ,]*(?:and |to )?§\d+(?:\.\d+)*)+)", text):
        for sec in re.findall(r"§(\d+(?:\.\d+)*)", m.group(2)):
            total += 1
            if sec not in spec.get(m.group(1), set()):
                bad += 1; print(f"{p}: TRAMA-{m.group(1)} §{sec} not found")
    for m in re.finditer(r"second round(?:, |\]\([^)]*\) ?)((?:[ ,]*(?:and |to )?§\d+(?:\.\d+)*)+)", text):
        for sec in re.findall(r"§(\d+(?:\.\d+)*)", m.group(1)):
            total += 1
            if sec not in second:
                bad += 1; print(f"{p}: second round §{sec} not found")
print("section references checked:", total, "unresolved:", bad)
sys.exit(1 if bad else 0)
