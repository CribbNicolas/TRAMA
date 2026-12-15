// Usage: node cardtok.mjs OUT_DIR CRATE...   (OUT_DIR as written by round3.sh)
// Counts o200k_base tokens of the final cards (one `tool` line each) against the rustdoc
// text of the same functions, whole and first paragraph only, and the tokens of the
// joined tool names against the Rust method names.
import { Tiktoken } from "js-tiktoken/lite";
import o200k from "js-tiktoken/ranks/o200k_base";
import fs from "fs";
const enc = new Tiktoken(o200k);
const tok = (s) => enc.encode(s).length;
const [dir, ...crates] = process.argv.slice(2);
for (const c of crates) {
  const docs = JSON.parse(fs.readFileSync(`${dir}/${c}.docs.json`, "utf8"));
  const lines = fs.readFileSync(`${dir}/${c}.final.cards`, "utf8").split("\n");
  let n = 0, card = 0, full = 0, first = 0, joined = 0, method = 0, types = 0;
  for (let i = 0; i < lines.length; i++) {
    if (lines[i].startsWith("type ")) { types += tok(lines[i]); continue; }
    if (!lines[i].startsWith("tool ")) continue;
    const rust = lines[i - 1].replace("/// ", "").split("::").slice(1);
    const d = docs[rust.join(".")] || "";
    n++; card += tok(lines[i]); full += tok(d); first += tok(d.split(/\n\s*\n/)[0]);
    joined += tok(lines[i].match(/^tool \w+\.(\w+)\(/)[1]); method += tok(rust[rust.length - 1]);
  }
  const f = (x) => (x / n).toFixed(1);
  console.log(`${c}: ${n} cards, ${card + types} tokens with the record types (${f(card)} per card); ` +
    `rustdoc text ${full} (${f(full)} per function), first paragraph ${first} (${f(first)}); ` +
    `tool name ${f(joined)} tokens against ${f(method)} for the Rust method name`);
}
