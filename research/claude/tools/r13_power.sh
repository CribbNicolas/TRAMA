#!/usr/bin/env bash
# Round 13: what T-009's first run can resolve. Token lengths of round 4's programs, their spread,
# and a simulation of the 44 cells. Usage: research/claude/tools/r13_power.sh (from the repository root).
# Needs Python 3 and Node with research/claude/tools/node_modules (js-tiktoken) already installed.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
out="$here/data/round-13"
mkdir -p "$out"
node "$here/tools/r13_lengths.mjs" "$here/data/round-4" > "$out/lengths.tsv"
python3 -I "$here/tools/r13_spread.py" "$out/lengths.tsv" > "$out/spread.tsv"
python3 -I "$here/tools/r13_power.py" > "$out/power.tsv"
{ python3 --version; node --version; } > "$out/versions.txt"
cat "$out/spread.tsv"
