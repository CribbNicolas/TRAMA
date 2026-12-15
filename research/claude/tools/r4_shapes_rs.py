#!/usr/bin/env python3
"""Classify in-place updates in Rust files (a lexical heuristic). Usage: shapes_rs.py [-v] FILE...
Classes as in shapes_py.py:
  update       a std method that changes its receiver and returns nothing useful, or whose result is dropped
  update_ret   a std method that changes its receiver and whose result is used (let x = s.pop(), while let Some(x) = q.pop_front())
  through_ref  a write through a returned mutable reference: entry(..).or_insert(..), get_mut, iter_mut, last_mut,
               values_mut, first_mut, as_mut_slice, chunks_mut
  place        an assignment or compound assignment whose left side indexes or names a field (a[i] = v, a[i] += 1, s.f = v, *r = v)
  upsert       entry(..).or_insert* / or_default (counted also as through_ref)
  mut_param    a `&mut` parameter of a function the file defines; mut_param_2nd: one that is not the first parameter
"""
import collections, json, re, sys

UNIT = r"push|push_str|push_back|push_front|sort|sort_unstable|sort_by|sort_by_key|sort_unstable_by|sort_unstable_by_key|reverse|extend|extend_from_slice|truncate|clear|retain|dedup|dedup_by_key|swap|resize|fill|rotate_left|rotate_right|append"
RET = r"pop|pop_front|pop_back|remove|swap_remove|insert|take|replace|drain|split_off|pop_first|pop_last|remove_entry"
REF = r"get_mut|iter_mut|last_mut|first_mut|values_mut|as_mut_slice|chunks_mut|split_at_mut|entry"
verbose = "-v" in sys.argv
files = [f for f in sys.argv[1:] if f != "-v"]
c = collections.Counter()


def site(kind, f, n, line):
    c[kind] += 1
    if verbose:
        print(f"{kind:12} {f}:{n} {line.strip()[:90]}")


for f in files:
    for n, raw in enumerate(open(f, encoding="utf-8"), 1):
        line = re.sub(r"//.*", "", raw)
        line = re.sub(r'"(\\.|[^"\\])*"', '""', line)
        for m in re.finditer(r"\bfn\s+\w+\s*(<[^>]*>)?\s*\(([^)]*)\)", line):
            params = [p for p in m.group(2).split(",") if p.strip()]
            for k, p in enumerate(params):
                if "&mut" in p or re.search(r"&\s*'\w+\s+mut", p):
                    site("mut_param", f, n, line)
                    if k > 0 and not params[0].strip().startswith(("&mut self", "&self", "self", "mut self")):
                        site("mut_param_2nd", f, n, line)
        for m in re.finditer(r"\.(" + REF + r")\s*\(", line):
            if m.group(1) == "entry":
                if re.search(r"\.entry\s*\(.*\)\s*\.(or_insert|or_insert_with|or_default|and_modify)", line):
                    site("through_ref", f, n, line)
                    site("upsert", f, n, line)
            else:
                site("through_ref", f, n, line)
        for m in re.finditer(r"\.(" + UNIT + r")\s*\(", line):
            site("update", f, n, line)
        for m in re.finditer(r"(\S*)\.(" + RET + r")\s*\(", line):
            if m.group(2) in ("take", "replace") and "::" in m.group(1):
                continue  # mem::take / mem::replace are handled below
            stmt = line.strip()
            dropped = re.match(r"[\w.\[\]]+\s*\.\s*(" + RET + r")\s*\(.*\)\s*;\s*$", stmt) is not None
            site("update" if dropped else "update_ret", f, n, line)
        for m in re.finditer(r"mem::(take|replace|swap)\s*\(", line):
            site("update_ret" if m.group(1) != "swap" else "update", f, n, line)
        if re.search(r"(\]|\.\w+|^\s*\*\w+)\s*([+\-*/%|&^]|<<|>>)?=(?!=)", line) and not re.search(r"\b(let|if|while|match|==|<=|>=|!=)\b", line.split("=")[0]):
            lhs = line.split("=")[0]
            if re.search(r"\]|\.\w+\s*[+\-*/%|&^]?$|^\s*\*\w+", lhs.rstrip()):
                site("place", f, n, line)
print(json.dumps(dict(sorted(c.items())), sort_keys=True))
