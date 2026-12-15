// Cases for the rules of events.mjs that sort shell commands into kinds.
//
// Usage:  node tools/studies/reading/events.test.mjs   (after npm ci in this folder)
// Offline. It exits non-zero when a case fails and prints the parse of that command.
import { classify, parseShell } from "./events.mjs";

const cases = [
  ["cat src/build/_util.py", "view"],
  ["cd /build && sed -n '1,200p' tests/test_projectbuilder.py", "view"],
  ['cat src/build/_compat/importlib.py && echo "---PYVER---" && python --version', "mixed"],
  ["ls -la && echo \"---\" && find . -name \"*.py\" -path \"*build*\" | head -50", "search"],
  ['grep -rn "check_dependency" /build/docs/ | head -40', "search"],
  ["python -m pytest tests/x.py -q 2>&1 | tail -30", "run"],
  ["cat > /tmp/t.py << 'EOF'\nimport os\nprint(1 && 2 | 3)\nEOF\npython /tmp/t.py", "run"],
  ["cat <<'EOF' > /tmp/a.txt\nhello; ls\nEOF", "edit"],
  ["python - <<'EOF'\nimport re\nprint('a')\nEOF", "run"],
  ["find . -name '*.py' | xargs grep -l foo", "search"],
  ["git --no-pager diff src/build/_util.py", "view"],
  ["git log --oneline -8 -- src/build/_util.py", "search"],
  ["sed -i 's/a/b/' x.py && python x.py", "run"],
  ["cd /build && submit", "other"],
  ["edit 1:68 << 'EOF'\nfoo\nEOF", "edit"],
  ["open src/build/_util.py 40", "view"],
  ["head -n 50 src/a.py | grep def", "search"],
  ["echo hi > /dev/null; true", "other"],
  ['PYTHONPATH=src python -c "import build; print(1)"', "run"],
  ["timeout 60 pytest -x", "run"],
  ["rm -f /tmp/t.py", "edit"],
  ["(cd tests && ls)", "search"],
  ["for f in a b; do cat $f; done", "view"],
  ["echo 2 > /tmp/n.txt", "edit"],
  ["python x.py 2>/dev/null | tail -5", "run"],
  ["ls <home>/.claude/memory/ && cat <home>/.claude/memory/MEMORY.md", "mixed"],
  ["cd /tmp/dl && tar xzf b.tar.gz && sed -n '1,90p' b/src/u.py", "view"],
];
let bad = 0;
for (const [c, want] of cases) {
  const got = classify(c).kind;
  if (got !== want) { bad++; console.log("FAIL", JSON.stringify(c), "want", want, "got", got, JSON.stringify(parseShell(c))); }
}
console.log(`${cases.length - bad} of ${cases.length} cases sorted as expected`);
process.exitCode = bad ? 1 : 0;
