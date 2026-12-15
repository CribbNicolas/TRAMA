#!/usr/bin/env bash
# Round 11: run the behaviour comparison of ADR-0012 decision 5 on pairs of versions under four generators.
# Usage: research/claude/tools/r11_collide.sh   (from the repository root). Needs Python 3 only.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
out="$here/data/round-11/out"
mkdir -p "$out"
python3 -I "$here/data/round-11/collide.py" 200 > "$out/collide.tsv"
python3 --version > "$out/versions.txt"
wc -l "$out/collide.tsv" | sed "s#$out/##"
