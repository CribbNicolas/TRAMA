#!/bin/sh
# Round 3, end to end: rustdoc JSON for regex and serde_json, cards and shims, rustc's
# verdict, the final cards, and the smoke test. Run from the repository root; needs a
# Rust toolchain (stable is enough: RUSTC_BOOTSTRAP enables rustdoc's JSON output) and
# network access to crates.io. Work happens in a temporary folder.
set -eu
here=$(pwd)/research/claude
work=$(mktemp -d)
mkdir -p "$work/docs/src" "$work/out"
printf '[package]\nname = "docs"\nversion = "0.1.0"\nedition = "2024"\n\n[dependencies]\nregex = "=1.13.2"\nserde_json = "=1.0.157"\n' > "$work/docs/Cargo.toml"
: > "$work/docs/src/lib.rs"
for c in regex serde_json; do
  (cd "$work/docs" && RUSTC_BOOTSTRAP=1 cargo rustdoc -q -p "$c" -- -Z unstable-options --output-format json)
  python3 -I "$here/tools/cards.py" "$work/docs/target/doc/$c.json" "$c" "$work/out"
done
cp -r "$here/data/round-3/shimcheck" "$work/shimcheck"
cp "$work/out/regex_shims.rs" "$work/out/serde_json_shims.rs" "$work/shimcheck/src/"
(cd "$work/shimcheck" && CARGO_TARGET_DIR="$work/docs/target" cargo build -q --lib --message-format=json > "$work/build.json" 2>/dev/null || true)
python3 -I "$here/tools/pick.py" "$work/build.json" "$work/out" regex serde_json
cp "$work/out/regex_final_shims.rs" "$work/shimcheck/src/regex_shims.rs"
cp "$work/out/serde_json_final_shims.rs" "$work/shimcheck/src/serde_json_shims.rs"
(cd "$work/shimcheck" && CARGO_TARGET_DIR="$work/docs/target" cargo test -q)
echo "outputs in $work/out"
