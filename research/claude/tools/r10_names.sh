#!/usr/bin/env bash
# Round 10: run the nearest spelling of the prelude entries whose meaning a habit may carry another way, in Python,
# JavaScript, Rust (release and debug), Go and Java; run spec/examples/shop.trama's `top` under three readings of
# `sort_desc` and two Rust spellings against its laws; run the round-4 arms' top_words on a tie. Writes data/round-10/out/.
# Usage: research/claude/tools/r10_names.sh   (from the repository root)
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
root="$(cd "$here/../.." && pwd)"
src="$here/data/round-10/donors"
out="$here/data/round-10/out"
arms="$root/docs/review/_records/round-4/work/J2"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$out"
nojava() { grep -v JAVA_TOOL_OPTIONS || true; }

python3 -I "$src/names.py" > "$out/python.tsv"
node "$src/names.js" > "$out/javascript.tsv"
rustc -O --edition 2021 -o "$work/names_rel" "$src/names.rs" && "$work/names_rel" 2>/dev/null > "$out/rust-release.tsv"
rustc --edition 2021 -o "$work/names_dbg" "$src/names.rs" && "$work/names_dbg" 2>/dev/null | grep '^L6' > "$out/rust-debug-L6.tsv"
mkdir -p "$work/go" && cp "$src/names.go" "$work/go/main.go" && (cd "$work/go" && go mod init r10 >/dev/null 2>&1 && go run main.go) > "$out/go.tsv"
javac -d "$work" "$src/Names.java" 2>&1 | nojava
java -cp "$work" Names 2>&1 | nojava > "$out/java.tsv"

python3 -I "$src/shop_ties.py" "$work/cases.txt" > /dev/null
rustc -O --edition 2021 -o "$work/shop" "$src/shop_ties.rs" && "$work/shop" "$work/cases.txt" > "$work/rust-shop.tsv"
python3 -I "$src/shop_ties.py" "$work/cases.txt" "$work/rust-shop.tsv" > "$out/shop-ties.tsv"
(cd "$work" && sha256sum cases.txt) > "$out/shop-cases.sha256"

cat "$arms/rs/t01_top_words.rs" "$src/t01_main.rs" > "$work/t01.rs"
rustc -O --edition 2021 -o "$work/t01" "$work/t01.rs" 2>/dev/null
{ "$work/t01"; python3 -I "$src/t01_ties.py" "$arms/py/t01_top_words.py"; } > "$out/t01-ties.tsv"

{
  python3 --version; echo "node $(node --version)"; rustc --version; go version
  java -version 2>&1 | nojava | head -1
} > "$out/versions.txt"
wc -l "$out"/*.tsv | sed "s#$out/##"
