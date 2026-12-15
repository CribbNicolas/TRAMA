#!/usr/bin/env python3
"""Round 6: what a change to a function costs to write as search/replace edits, against sending the whole function
again. Reads a git history; for each commit with one parent and each modified Python file that parses before and
after, it splits the change into hunks (difflib over lines), finds the innermost function (def or async def, with its
decorators) in the new file that holds each hunk, and writes one JSON line per (commit, file, function) with the texts
whose tokens are counted later by r6_tok.mjs:
  whole   the function as it is after the commit (what a whole-definition edit sends)
  minimal for each hunk, the old lines and the new lines with no context
  file    for each hunk, old and new lines widened by context lines until the old text occurs once in the old file,
          as an exact search/replace edit needs (one line of context for a pure insertion)
  scoped  the same, but the old text need only occur once inside the old version of the function (ADR-0012 decision 4
          scopes `old` to one definition)
Hunks outside any function (imports, module or class level) and functions new in the commit are counted apart.
Usage: r6_edits.py REPO_DIR N_COMMITS [REV] > out.jsonl  (REV defaults to HEAD; round 6 pins one per repository)   (prints a summary of what it skipped on stderr)"""
import ast, difflib, json, subprocess, sys
repo, N = sys.argv[1], int(sys.argv[2]); rev = sys.argv[3] if len(sys.argv) > 3 else "HEAD"
def git(*a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, errors="replace").stdout
skip = {"merge_or_root": 0, "parse_error": 0, "hunk_outside_function": 0, "new_function": 0, "files": 0, "commits": 0}
def funcs(tree):
    out = []
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = min([n.lineno] + [d.lineno for d in n.decorator_list])
            out.append((start - 1, n.end_lineno, n.name))  # 0-based [start, end)
    return out
def innermost(fs, a, b):
    # innermost function whose span holds lines [a, b) (b == a for a pure deletion: the position)
    best = None
    for s, e, name in fs:
        if s <= a and (b <= e if b > a else a < e):
            if best is None or e - s < best[1] - best[0]: best = (s, e, name)
    return best
def count(hay, needle):
    if not needle: return 10**9
    n, k = 0, len(needle)
    for i in range(len(hay) - k + 1):
        if hay[i:i + k] == needle: n += 1
        if n > 1: return n
    return n
def widen(old, new, i1, i2, j1, j2, lo, hi):
    """Widen hunk old[i1:i2] -> new[j1:j2] by equal context lines inside old[lo:hi] until old text is unique there."""
    a, b, c, d = i1, i2, j1, j2
    if a == b:  # pure insertion: needs an anchor line
        if a > lo: a, c = a - 1, c - 1
        elif b < hi: b, d = b + 1, d + 1
    turn = 0
    while count(old[lo:hi], old[a:b]) != 1:
        if turn % 2 == 0 and a > lo: a, c = a - 1, c - 1
        elif b < hi: b, d = b + 1, d + 1
        elif a > lo: a, c = a - 1, c - 1
        else: break
        turn += 1
    return "\n".join(old[a:b]), "\n".join(new[c:d])
commits = git("log", "--no-merges", f"-n{N}", "--format=%H %P", rev, "--", "*.py").split("\n")
for line in filter(None, commits):
    h, *parents = line.split()
    if len(parents) != 1: skip["merge_or_root"] += 1; continue
    skip["commits"] += 1
    for row in git("diff", "--name-status", "--no-renames", parents[0], h, "--", "*.py").split("\n"):
        if not row.startswith("M\t"): continue
        path = row[2:]
        a_txt, b_txt = git("show", f"{parents[0]}:{path}"), git("show", f"{h}:{path}")
        try: fa, fb = funcs(ast.parse(a_txt)), funcs(ast.parse(b_txt))
        except Exception: skip["parse_error"] += 1; continue
        skip["files"] += 1
        old, new = a_txt.split("\n"), b_txt.split("\n")
        groups = {}
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
            if tag == "equal": continue
            fn = innermost(fb, j1, j2)
            if fn is None: skip["hunk_outside_function"] += 1; continue
            ofs = [f for f in fa if f[2] == fn[2] and f[0] <= i1 and (i2 <= f[1] if i2 > i1 else i1 < f[1])]
            if not ofs: skip["new_function"] += 1; continue
            of = min(ofs, key=lambda f: f[1] - f[0])
            g = groups.setdefault(fn, {"commit": h[:12], "file": path, "function": fn[2], "lines": fn[1] - fn[0],
                                       "whole": "\n".join(new[fn[0]:fn[1]]), "minimal": [], "file_edits": [], "scoped": []})
            g["minimal"].append(["\n".join(old[i1:i2]), "\n".join(new[j1:j2])])
            g["file_edits"].append(list(widen(old, new, i1, i2, j1, j2, 0, len(old))))
            g["scoped"].append(list(widen(old, new, i1, i2, j1, j2, of[0], of[1])))
        for g in groups.values():
            g["hunks"] = len(g["minimal"]); print(json.dumps(g))
print(json.dumps(skip), file=sys.stderr)
