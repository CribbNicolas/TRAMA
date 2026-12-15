#!/usr/bin/env bash
# Round 12: tokens of a definition's card against the definition, in TRAMA and in Python's standard library.
# Usage: research/claude/tools/r12_cards.sh   (from the repository root). Needs Python 3 and Node with
# research/claude/tools/node_modules (js-tiktoken) already installed.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
root="$(cd "$here/../.." && pwd)"
out="$here/data/round-12/out"
tmp="$(mktemp -d)"
mkdir -p "$out"
stdlib="$(python3 -I -c 'import sysconfig; print(sysconfig.get_paths()["stdlib"])')"
python3 -I "$here/data/round-12/trama_defs.py" "$root" > "$tmp/trama_defs.jsonl"
python3 -I "$here/data/round-12/py_defs.py" "$stdlib" > "$tmp/py_defs.jsonl"
node "$here/tools/r12_cards.mjs" "$tmp/trama_defs.jsonl" "$tmp/py_defs.jsonl" "$out" > /dev/null
{ python3 --version; node --version; echo "stdlib $stdlib"; sha256sum "$tmp/py_defs.jsonl" | cut -d' ' -f1; } > "$out/versions.txt"
wc -l "$out/trama.tsv" "$out/summary.tsv" | sed "s#$out/##"
