// Round 6: token counts for r6_edits.py output, o200k_base (js-tiktoken 1.0.21, pinned in package.json beside this file).
// Usage: node r6_tok.mjs < edits.jsonl > counts.tsv   Columns: commit, file, function, lines, hunks, whole, minimal, file_edits, scoped, whole_nodoc
import { Tiktoken } from "js-tiktoken/lite";
import o200k_base from "js-tiktoken/ranks/o200k_base";
import { createInterface } from "node:readline";
const enc = new Tiktoken(o200k_base);
const t = (s) => (s ? enc.encode(s).length : 0);
const pairs = (xs) => xs.reduce((n, [a, b]) => n + t(a) + t(b), 0);
console.log(["commit", "file", "function", "lines", "hunks", "whole", "minimal", "file_edits", "scoped", "whole_nodoc"].join("\t"));
for await (const line of createInterface({ input: process.stdin })) {
  if (!line) continue;
  const g = JSON.parse(line);
  console.log([g.commit, g.file, g.function, g.lines, g.hunks, t(g.whole), pairs(g.minimal), pairs(g.file_edits), pairs(g.scoped), t(g.whole_nodoc ?? g.whole)].join("\t"));
}
