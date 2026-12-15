#!/usr/bin/env bash
# Round 9: run the nearest donor spelling of J3's adversarial cases that have a run-time answer
# (docs/review/_records/round-5/work/J3/adversarial/programs.md) in Python, JavaScript, Rust, Go, Java and C,
# and compile the Rust (and one Go) spellings that the compilers refuse. Writes data/round-9/out/.
# Usage: research/claude/tools/r9_order.sh   (from the repository root)
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
src="$here/data/round-9/donors"
out="$here/data/round-9/out"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$out"
nojava() { grep -v JAVA_TOOL_OPTIONS || true; }

python3 -I "$src/order.py" > "$out/python.tsv"
node "$src/order.js" > "$out/javascript.tsv"
rustc -O --edition 2021 -o "$work/order_rs" "$src/order.rs" && "$work/order_rs" > "$out/rust.tsv"
mkdir -p "$work/go" && cp "$src/order.go" "$work/go/main.go" && (cd "$work/go" && go mod init r9 >/dev/null 2>&1 && go run main.go) > "$out/go.tsv"
javac -d "$work" "$src/Order.java" 2>&1 | nojava
java -cp "$work" Order 2>&1 | nojava > "$out/java.tsv"
{
  for o in -O0 -O2; do
    gcc $o -o "$work/order_c" "$src/order.c" && printf "gcc %s: " "$o" && "$work/order_c"
  done
} > "$out/c.tsv"
root="$(cd "$here/../.." && pwd)"
cat "$root/docs/review/_records/round-4/work/J1/rust/trama_rt.rs" "$src/spike_sort.rs" > "$work/spike.rs"
rustc -O --edition 2021 -o "$work/spike" "$work/spike.rs" && "$work/spike" 2>/dev/null > "$out/rust-spike.tsv"
for f in "$src"/refused/*.rs; do
  msg="$(rustc --edition 2021 -o "$work/refused" "$f" 2>&1 || true)"
  first="$(printf "%s\n" "$msg" | grep -E '^error' | head -1 || true)"
  printf "%s\t%s\n" "$(basename "$f")" "${first:-accepted}"
done > "$out/rust-refused.tsv"
mkdir -p "$work/goref" && cp "$src/refused/i3.go" "$work/goref/main.go"
msg="$(cd "$work/goref" && go mod init r9ref >/dev/null 2>&1 && go build -o /dev/null . 2>&1 || true)"
first="$(printf "%s\n" "$msg" | grep -v '^#' | head -1 | sed 's#^\./main.go#i3.go#' || true)"
printf "i3.go\t%s\n" "${first:-accepted}" > "$out/go-refused.tsv"
{
  python3 --version; echo "node $(node --version)"; rustc --version; go version
  java -version 2>&1 | nojava | head -1; gcc --version | head -1
} > "$out/versions.txt"
wc -l "$out"/*.tsv | sed "s#$out/##"
