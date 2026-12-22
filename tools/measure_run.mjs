// Where the generated tokens of a run went: thinking, program, and the laws of the TRAMA programs.
//
// Usage:  (cd tools && npm ci) && node tools/measure_run.mjs docs/eval/runs/<run id>
//
// Thinking is what the provider reports for the call. The text of a program is counted with
// `o200k_base`, which is not the model's own tokenizer: read its ratios, not its sums. First
// attempts only; a ratio is the geometric mean over tasks, with its 95% interval (Student's t).
import { getEncoding } from "js-tiktoken";
import fs from "node:fs";
import path from "node:path";

const T95 = [0, 12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.16, 2.145, 2.131, 2.12, 2.11, 2.101, 2.093, 2.086];
const encoding = getEncoding("o200k_base");
const count = (text) => encoding.encode(text).length;
const dir = process.argv[2];
if (!dir) { console.error("usage: node tools/measure_run.mjs docs/eval/runs/<run id>"); process.exit(2); }

const tasks = {}, totals = {};
let laws = 0, withLaws = 0;
for (const line of fs.readFileSync(path.join(dir, "calls.jsonl"), "utf8").trim().split("\n")) {
  const call = JSON.parse(line);
  if (call.attempt !== 1 || typeof call.raw?.result !== "string") continue;
  const [task, language] = call.cell.split("/");
  const blocks = [...call.raw.result.matchAll(/```\w*\n([\s\S]*?)\n?```/g)];
  const program = blocks.length ? blocks.at(-1)[1] : call.raw.result;
  const lines = program.split("\n"), kept = lines.filter((l) => !(language === "trama" && l.startsWith("law ")));
  if (kept.length < lines.length) { laws += lines.length - kept.length; withLaws += 1; }
  const thinking = call.raw.usage.output_tokens_details?.thinking_tokens ?? 0;
  const row = { generated: call.usage.output, thinking, "answer (generated less thinking)": call.usage.output - thinking,
    "program text": count(program), "program text without laws": count(kept.join("\n").trimEnd()) };
  ((tasks[task] ??= {})[language] ??= []).push(row);
  const total = (totals[language] ??= {});
  for (const key in row) total[key] = (total[key] ?? 0) + row[key];
}

const languages = Object.keys(totals), measures = Object.keys(totals[languages[0]]);
console.log(`| Sum over cells | ${languages.join(" | ")} |\n|---|${languages.map(() => "---:|").join("")}`);
for (const m of measures) console.log(`| ${m} | ${languages.map((l) => totals[l][m].toLocaleString("en-US")).join(" | ")} |`);
if (!languages.includes("trama")) process.exit(0);
console.log(`\nLaws: ${laws}, in ${withLaws} answers.\n\n| Ratio | Measure | Ratio | 95% interval |\n|---|---|---:|---|`);
for (const base of languages.filter((l) => l !== "trama")) for (const m of measures.filter((x) => x !== "thinking")) {
  const mean = (rows) => rows.reduce((a, r) => a + r[m], 0) / rows.length;
  const logs = Object.values(tasks).filter((t) => t.trama && t[base]).map((t) => Math.log(mean(t.trama) / mean(t[base])));
  const n = logs.length, mu = logs.reduce((a, b) => a + b, 0) / n;
  const half = T95[n - 1] * Math.sqrt(logs.reduce((a, x) => a + (x - mu) ** 2, 0) / (n - 1) / n);
  console.log(`| TRAMA over ${base} | ${m} | ${Math.exp(mu).toFixed(2)} | ${Math.exp(mu - half).toFixed(2)} to ${Math.exp(mu + half).toFixed(2)} |`);
}
