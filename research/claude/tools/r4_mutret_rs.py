#!/usr/bin/env python3
"""Classify the return type of every fn with a `&mut self` receiver (or a &mut first parameter) in Rust files.
Usage: mutret_rs.py [-v] FILE...  Trait impls named drop/next/fmt are reported apart (trait_method).
Classes: unit; unit_or_fail (Result<(), E>); flag (bool); value (Option<T>, Result<T, E> with T not (), or a plain T);
mut_borrow (&mut ...)."""
import collections, json, re, sys
verbose = "-v" in sys.argv
c = collections.Counter()
for f in [a for a in sys.argv[1:] if a != "-v"]:
    src = open(f, encoding="utf-8").read()
    for m in re.finditer(r"\bfn\s+(\w+)\s*(<[^>{]*>)?\s*\(\s*(&\s*mut\s+self|\w+\s*:\s*&\s*mut\s+[^,)]+)[^)]*\)\s*(->\s*([^{]+?))?\s*(where[^{]*)?\{", src):
        name, ret = m.group(1), (m.group(5) or "").strip()
        if name in ("drop", "next", "fmt", "next_back"):
            k = "trait_method"
        elif ret in ("", "()"):
            k = "unit"
        elif re.fullmatch(r"Result<\s*\(\)\s*,.*>", ret):
            k = "unit_or_fail"
        elif ret == "bool":
            k = "flag"
        elif ret.startswith("&mut") or ret.startswith("&'"):
            k = "mut_borrow"
        else:
            k = "value"
        c[k] += 1
        if verbose:
            print(f"{k:13} {f}:{src[:m.start()].count(chr(10))+1} fn {name} -> {ret or '()'}")
print(json.dumps(dict(sorted(c.items()))))
