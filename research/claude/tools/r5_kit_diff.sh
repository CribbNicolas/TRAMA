#!/bin/sh
# Round 5: differential test of the census-kit samples of round 4 (3 Python, 3 Rust) on generated and hand-picked inputs.
# Run from the repository root. Needs python3 and rustc. Usage: sh research/claude/tools/r5_kit_diff.sh [SEED] [N]
set -e
SEED=${1:-1}; N=${2:-100}
T=research/claude/tools; K=research/claude/data/round-4/kit
W=$(mktemp -d)
python3 -I $T/r5_gen_cases.py "$SEED" "$N" > "$W/random.json"
python3 -I $T/r5_probe_cases.py > "$W/probes.json"
for set in random probes; do
  for s in s1 s2 s3; do
    python3 -I $T/r5_gen_rs_main.py "$W/$set.json" $K/$s/rs > "$W/main_$s.rs"
    rustc --edition 2021 -C opt-level=0 -C overflow-checks=on -o "$W/rs_$s" "$W/main_$s.rs"
    "$W/rs_$s" > "$W/${set}_rs_$s.json"
    python3 -I $T/r5_run_py.py "$W/$set.json" $K/$s/py > "$W/${set}_py_$s.json"
  done
  echo "== $set"
  python3 -I $T/r5_compare.py "$W/$set.json" py1="$W/${set}_py_s1.json" py2="$W/${set}_py_s2.json" py3="$W/${set}_py_s3.json" \
    rs1="$W/${set}_rs_s1.json" rs2="$W/${set}_rs_s2.json" rs3="$W/${set}_rs_s3.json"
done
echo "inputs and outputs are in $W"
