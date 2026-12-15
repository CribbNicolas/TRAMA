#!/bin/sh
# Round 7: run each donor-side hazard file with its own toolchain and print what it does.
# The TRAMA side of each hazard is a .tprobe file, read by the reference parser.
# Usage: sh tools/r7_hazards.sh > data/round-7/hazards.txt   (from research/claude)
cd "$(dirname "$0")/../data/round-7/hazards" || exit 1
T=$(mktemp -d)
H=$(pwd)
run() { echo "## $1"; shift; "$@" 2>&1 | grep -v '^Picked up JAVA_TOOL_OPTIONS' | grep -v '^ *\^' | sed -e "s#$T#TMP#g" -e "s#file://$H/##" -e "s#$H/##" | head -4; echo; }
for f in predec octal; do
  run "$f.py (python3)" python3 "$f.py"
  run "$f.rs (rustc)" sh -c "rustc -o $T/$f $f.rs 2>&1 | grep -E '^(error|warning)' | head -2; [ -x $T/$f ] && $T/$f"
  run "$f.go (go run)" go run "$f.go"
  run "$f.c (gcc)" sh -c "gcc -o $T/$f $f.c && $T/$f"
  J=$(echo "$f" | sed 's/^./\U&/')
  run "$J.java (javac, java)" sh -c "javac -d $T $J.java && java -cp $T $J"
done
run "predec.js (node)" node predec.js
run "octal.cjs (node, script)" node octal.cjs
run "octal.mjs (node, module)" sh -c "node octal.mjs 2>&1 | grep -E 'Error'"
run "escape.py (python3)" python3 -W default escape.py
run "escape.js (node)" node escape.js
run "escape_x.rs (rustc)" sh -c "rustc -o $T/ex escape_x.rs 2>&1 | grep -E '^error' | head -1; [ -x $T/ex ] && $T/ex"
run "escape_q.rs (rustc)" sh -c "rustc -o $T/eq escape_q.rs 2>&1 | grep -E '^error' | head -1; [ -x $T/eq ] && $T/eq"
run "escape_x.go (go run)" go run escape_x.go
run "escape_q.go (go run)" go run escape_q.go
run "EscapeQ.java (javac)" sh -c "javac -d $T EscapeQ.java 2>&1 | grep -E 'error'"
run "notprec.py (python3)" python3 notprec.py
run "floordiv.py (python3)" python3 floordiv.py
for f in *.tprobe; do
  run "$f (TRAMA reference parser, via r7_tree.py)" python3 ../../../tools/r7_tree.py "$f"
done
rm -rf "$T"
