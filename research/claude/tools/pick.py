#!/usr/bin/env python3
"""Read `cargo build --message-format=json` output and the shim files; for each generic
function, report the candidates rustc accepted and keep the first one.

Usage: python3 pick.py BUILD_JSON OUT_DIR CRATE [CRATE ...]
OUT_DIR is where cards.py wrote CRATE.cards and CRATE_shims.rs; the build must have
compiled those shim files unchanged. Writes CRATE.final.cards and CRATE_final_shims.rs.
Each shim is one line, so an error's line number names the shim it belongs to.
"""
import collections
import json
import pathlib
import re
import sys

build, out_dir, crates = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3:]
bad = collections.defaultdict(set)  # file name -> lines with an error
for line in open(build, encoding="utf-8"):
    m = json.loads(line)
    if m.get("reason") != "compiler-message" or m["message"]["level"] != "error":
        continue
    for sp in m["message"]["spans"]:
        if sp["is_primary"]:
            bad[pathlib.Path(sp["file_name"]).name].add(sp["line_start"])
for crate in crates:
    fname = f"{crate}_shims.rs"
    lines = (out_dir / fname).read_text(encoding="utf-8").splitlines()
    plain_ok = plain_bad = 0
    cands = collections.defaultdict(list)  # base -> [(k, ok)]
    for n, l in enumerate(lines, 1):
        m = re.match(r"pub fn (\w+?)(?:__cand(\d+))?\(", l)
        if not m:
            continue
        ok = n not in bad[fname]
        if m.group(2) is None:
            plain_ok += ok
            plain_bad += not ok
        else:
            cands[m.group(1)].append((int(m.group(2)), ok))
    kept = {b: min(k for k, ok in v if ok) for b, v in cands.items() if any(ok for _, ok in v)}
    print(f"{crate}: plain shims {plain_ok} accepted, {plain_bad} refused; generic functions "
          f"{len(kept)} of {len(cands)} have an accepted candidate")
    for b, v in sorted(cands.items()):
        print(f"  {b}: accepted {[k for k, ok in v if ok]} of {len(v)}")

# Final cards: every plain card, plus the first accepted candidate of each generic
# function, written as TRAMA `tool` definitions. A tool name has two segments
# (namespace.name) and a name has one signature (TRAMA-02), so the Rust path after the
# crate is joined into one snake_case name; the Rust path stays in a `///` line above.
def snake(seg):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", seg).lower()


for crate in crates:
    fname = f"{crate}_shims.rs"
    lines = (out_dir / fname).read_text(encoding="utf-8").splitlines()
    ok_shims = set()
    for n, l in enumerate(lines, 1):
        m = re.match(r"pub fn (\w+)\(", l)
        if m and n not in bad[fname]:
            ok_shims.add(m.group(1))
    out, done, types = [], set(), []
    cards = (out_dir / f"{crate}.cards").read_text(encoding="utf-8").splitlines()
    for c in cards:
        if c.startswith("type "):
            types.append(c)
            continue
        m = re.match(r"fn (\w+)\.([\w.]+)\((.*)\) -> (.*) ! \{(.*)\}(?:  -- candidate (\d+): .*)?$", c)
        qual, params, ret, eff, k = m.group(2), m.group(3), m.group(4), m.group(5), m.group(6)
        shim = qual.replace(".", "__") + ("" if k is None else f"__cand{k}")
        if shim not in ok_shims or qual in done:
            continue
        done.add(qual)
        effs = eff.split(", ")
        effs = [e for e in effs if not e.startswith("fail ")] + [e for e in effs if e.startswith("fail ")]
        name = "_".join(snake(s) for s in qual.split("."))
        out.append((name, f"/// {crate}::{qual.replace('.', '::')}\n"
                          f"tool {crate}.{name}({params}) -> {ret} ! {{{', '.join(effs)}}}"))
    names = collections.Counter(n for n, _ in out)
    (out_dir / f"{crate}.final.cards").write_text(
        "\n".join(types + [t for _, t in sorted(out)]) + "\n", encoding="utf-8")
    print(f"{crate}: {len(out)} final cards, {len(types)} owned records; {sum(v for v in names.values() if v > 1)} share a name")

# The shims rustc accepted, as a file that compiles on its own.
for crate in crates:
    fname = f"{crate}_shims.rs"
    lines = (out_dir / fname).read_text(encoding="utf-8").splitlines()
    keep = [l for n, l in enumerate(lines, 1) if not (l.startswith("pub fn ") and n in bad[fname])]
    (out_dir / f"{crate}_final_shims.rs").write_text("\n".join(keep) + "\n", encoding="utf-8")
