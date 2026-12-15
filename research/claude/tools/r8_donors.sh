#!/usr/bin/env bash
# Round 8: run the nearest donor spelling of each spec/cases row in Python, JavaScript, Rust, Go, Java and C,
# and the trim-set scan, and write one output file per language under data/round-8/out/.
# Usage: research/claude/tools/r8_donors.sh   (from the repository root)
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
src="$here/data/round-8/donors"
out="$here/data/round-8/out"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$out"
strip() { sed -e "s#$work#WORK#g" -e "s#$src#DONORS#g" | grep -v JAVA_TOOL_OPTIONS || true; }

{
  echo "# versions"
  python3 --version
  echo "node $(node --version)"
  rustc --version
  go version | sed 's/ linux.*//'
  javac -version 2>&1 | grep -v JAVA_TOOL_OPTIONS
  gcc --version | head -1
} > "$out/versions.txt"

python3 -I "$src/cases.py" > "$out/python.tsv"
node "$src/cases.js" > "$out/javascript.tsv"
rustc -O --edition 2021 -o "$work/cases_rs" "$src/cases.rs" && "$work/cases_rs" > "$out/rust.tsv"
mkdir -p "$work/go" && cp "$src/cases.go" "$work/go/main.go" && (cd "$work/go" && go mod init r8 >/dev/null 2>&1 && go run main.go) > "$out/go.tsv"
javac -d "$work" "$src/Cases.java" 2>&1 | strip
java -Dstdout.encoding=UTF-8 -cp "$work" Cases 2>&1 | strip > "$out/java.tsv"
gcc -O0 -o "$work/cases_c" "$src/cases.c" -lm && "$work/cases_c" > "$out/c.tsv"
# INT64_MIN % -1 is undefined in C; on x86-64 it stops the process with SIGFPE.
( "$work/cases_c" trap > /dev/null 2>&1; echo "div.min%-1	exit status $?" ) >> "$out/c.tsv" 2>/dev/null || true

{
  python3 -I "$src/trimset.py"
  node "$src/trimset.js"
  rustc -O -o "$work/trimset_rs" "$src/trimset.rs" && "$work/trimset_rs"
  mkdir -p "$work/ts" && cp "$src/trimset.go" "$work/ts/main.go" && (cd "$work/ts" && go mod init ts >/dev/null 2>&1 && go run main.go)
  javac -d "$work" "$src/TrimSet.java" 2>&1 | strip
  java -cp "$work" TrimSet 2>&1 | strip
  gcc -o "$work/trimset_c" "$src/trimset.c" && "$work/trimset_c"
} > "$out/trimset.tsv"
wc -l "$out"/*.tsv | sed "s#$out/##"
