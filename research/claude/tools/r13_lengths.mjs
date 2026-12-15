// Round 13: o200k_base tokens of each round-4 program (first attempts by Opus 5.5, three samples).
// Usage: node r13_lengths.mjs ROUND4_DATA_DIR > lengths.tsv
// Prints set, task, language, sample, tokens.
import { Tiktoken } from "js-tiktoken/lite";
import o200k from "js-tiktoken/ranks/o200k_base";
import fs from "fs";
import path from "path";
const enc = new Tiktoken(o200k);
const root = process.argv[2];
const rows = [["set", "task", "lang", "sample", "tokens"]];
for (const set of ["kit", "state"]) {
  for (const sample of ["s1", "s2", "s3"]) {
    for (const lang of ["py", "rs"]) {
      const dir = path.join(root, set, sample, lang);
      for (const f of fs.readdirSync(dir).sort()) {
        const text = fs.readFileSync(path.join(dir, f), "utf8");
        rows.push([set, f.replace(/\.(py|rs)$/, ""), lang, sample, String(enc.encode(text).length)]);
      }
    }
  }
}
process.stdout.write(rows.map((r) => r.join("\t")).join("\n") + "\n");
