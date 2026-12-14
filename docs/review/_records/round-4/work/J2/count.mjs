import { readFileSync, readdirSync } from "node:fs";
import { getEncoding } from "js-tiktoken";
const encs = ["o200k_base", "cl100k_base"].map((n) => [n, getEncoding(n)]);
const dirs = [["trama", ".trama"], ["py", ".py"], ["rs", ".rs"]];
const names = readdirSync("trama").map((f) => f.replace(".trama", "")).sort();
for (const [en, enc] of encs) {
  const tot = { trama: 0, py: 0, rs: 0 };
  const ch = { trama: 0, py: 0, rs: 0 };
  console.log(`== ${en}`);
  for (const n of names) {
    const row = [n.padEnd(22)];
    for (const [d, ext] of dirs) {
      const s = readFileSync(`${d}/${n}${ext}`, "utf8");
      const t = enc.encode(s).length;
      tot[d] += t; ch[d] += s.length;
      row.push(String(t).padStart(5));
    }
    console.log(row.join(" "));
  }
  console.log("TOTAL".padEnd(22), tot.trama, tot.py, tot.rs, "chars", ch.trama, ch.py, ch.rs);
  const g = names.slice(0, 8), s = names.slice(8);
  for (const [label, set] of [["general", g], ["speed", s]]) {
    const r = dirs.map(([d, ext]) => set.reduce((a, n) => a + enc.encode(readFileSync(`${d}/${n}${ext}`, "utf8")).length, 0));
    console.log(label.padEnd(22), r.join(" "));
  }
  if (process.argv[2]) for (const f of process.argv.slice(2)) console.log(f, enc.encode(readFileSync(f, "utf8")).length);
}
