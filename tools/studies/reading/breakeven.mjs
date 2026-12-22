// How much reading TRAMA would have to save, per change, to pay for what writing it costs (T-027).
//
// Usage:  node tools/studies/reading/breakeven.mjs DIR [--run docs/eval/runs/trama-first]
//
// DIR is the directory fetch.mjs wrote. For each run of the study (docs/research/data/reading):
//   reading   what its reads cost: each token written to the cache once and read again at every later step
//   extra     what writing the same change in TRAMA would add, from a run of the coarse tests:
//             the tokens generated beyond Python's, per token of Python program, times the tokens
//             of Python the change adds; and TRAMA's reference, written once and read at every step
//   share     extra / reading: the part of the reading that TRAMA has to make unnecessary
//
// Costs are in tokens of plain input: 5 for one of output, 2 to write one to the cache and 0.05 to
// read it from there. These are what Claude Code charged in the runs of docs/eval/runs; the script
// checks them against every call of the run it is given. `flat` counts every token as one instead.
//
// It assumes that the cost of writing found on small tasks holds, token for token, in a repository.
// Nothing has shown that. `all output` is the other extreme: everything the agent generated, its
// thinking and its commands included, grows as the coarse tests did.
import fs from "node:fs";
import path from "node:path";
import { tokens, runsIn } from "./events.mjs";

const dir = process.argv[2];
const at = process.argv.indexOf("--run");
const runDir = at > 0 ? process.argv[at + 1] : "docs/eval/runs/trama-first";
const OUT = 5, WRITE = 2, READ = 0.05, INPUT_PRICE = 4e-6;
// What the study's own model charged, Opus 4.8: 5 dollars a million of plain input, and 1.25, 0.1 and 5
// times that to write to the cache, to read from it and for output. These give the cost that every run of
// the generic scaffold reports; checked below. Used for what each part was of the cost of the run.
const THEN = { write: 1.25, read: 0.1, out: 5, price: 5e-6 };

const sum = { python: { generated: 0, program: 0 }, trama: { generated: 0, program: 0 } };
let worst = 0;
for (const line of fs.readFileSync(path.join(runDir, "calls.jsonl"), "utf8").trim().split("\n")) {
  const call = JSON.parse(line), u = call.usage, language = call.cell.split("/")[1];
  const cost = INPUT_PRICE * (u.input + WRITE * u.cache_write + READ * u.cache_read + OUT * u.output);
  worst = Math.max(worst, Math.abs(cost / u.cost_usd - 1));
  if (!sum[language] || call.attempt !== 1) continue;
  const blocks = [...call.raw.result.matchAll(/```\w*\n([\s\S]*?)\n?```/g)];
  sum[language].generated += u.output;
  sum[language].program += tokens(blocks.length ? blocks.at(-1)[1] : call.raw.result);
}
if (worst > 0.01) throw new Error(`the weights miss the cost of a call by ${(100 * worst).toFixed(1)}%`);
const perToken = (sum.trama.generated - sum.python.generated) / sum.python.program;
const growth = sum.trama.generated / sum.python.generated - 1;
const TARGET = 1.25;   // the target of T-027: tokens generated, TRAMA over Python
const atTarget = (TARGET - 1) * sum.python.generated / sum.python.program;
const reference = tokens(fs.readFileSync("docs/eval/reference/trama.md", "utf8").replace(/<!--.*?-->\n/gs, ""));

const table = (file) => {
  const [head, ...rows] = fs.readFileSync(path.join("docs/research/data/reading", file), "utf8").trim().split("\n").map((l) => l.split("\t"));
  return rows.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]])));
};
const steps = new Map(table("read.tsv").map((r) => [r.trajectory_id, Number(r.steps)]));
const chosen = new Map(table("ceiling.tsv").map((r) => [r.trajectory_id, r]));
const added = (diff) => {
  let python = false, out = [];
  for (const line of diff.split("\n")) {
    if (line.startsWith("+++ ")) python = line.trimEnd().endsWith(".py");
    else if (python && line.startsWith("+")) out.push(line.slice(1));
  }
  return tokens(out.join("\n"));
};

const found = {};
for (const run of runsIn(dir)) {
  const row = chosen.get(run.trajectory_id);
  if (!row) continue;
  const read = Number(row.read), turns = Number(row.token_turns), n = steps.get(run.trajectory_id);
  const written = added(run.model_patch), output = run.trajectory.usage.tokens.output;
  const reading = WRITE * read + READ * turns;
  const carry = WRITE * reference + READ * reference * n, generated = perToken * written;
  const usage = run.trajectory.usage, total = usage.cost_usd / THEN.price, then = THEN.write * read + THEN.read * turns;
  if (row.configuration.startsWith("swelike")) {
    const t = usage.tokens, cost = THEN.write * (t.input - t.cached_input) + THEN.read * t.cached_input + THEN.out * t.output;
    if (Math.abs(cost / total - 1) > 0.01) throw new Error(`the prices of then miss the cost of ${run.trajectory_id}`);
  }
  (found[row.configuration] ??= []).push({
    written, output, reading, "share, code only": (OUT * generated + carry) / reading, "of which the reference": carry / reading,
    "share, code only, at the target": (OUT * atTarget * written + carry) / reading,
    "share, all output": (OUT * growth * output + carry) / reading, "share, all output, at the target": (OUT * (TARGET - 1) * output + carry) / reading, "share, code only, flat": (generated + reference * n) / (read + turns),
    "reading, of the cost of the run": then / total, "output, of the cost of the run": THEN.out * output / total,
    "share, code only, at the prices of then": (THEN.out * generated + THEN.write * reference + THEN.read * reference * n) / then,
    ceiling: Number(row.ceiling_token_turns),
  });
}
const quantile = (xs, q) => { const s = [...xs].sort((a, b) => a - b), i = (s.length - 1) * q, k = Math.floor(i); return s[k] + (s[Math.min(k + 1, s.length - 1)] - s[k]) * (i - k); };
console.log(`From ${path.basename(runDir)}: ${perToken.toFixed(2)} tokens generated beyond Python's per token of Python program; ${growth.toFixed(2)} times Python's output more. Reference: ${reference} tokens.`);
console.log(`The weights give the cost of every call of that run within ${(100 * worst).toFixed(2)}%.\n`);
for (const [name, rows] of Object.entries(found)) {
  console.log(`${name}, ${rows.length} runs\n\n| Per run | Median | Quartiles |\n|---|---:|---|`);
  for (const key of Object.keys(rows[0])) {
    const xs = rows.map((r) => r[key]), show = (x) => key.startsWith("share") || key === "ceiling" || key.startsWith("of") || key.endsWith("of the run") ? `${(100 * x).toFixed(0)}%` : Math.round(x).toLocaleString("en-US");
    console.log(`| ${key} | ${show(quantile(xs, 0.5))} | ${show(quantile(xs, 0.25))} to ${show(quantile(xs, 0.75))} |`);
  }
  for (const key of ["share, code only", "share, code only, at the target", "share, all output", "share, all output, at the target"])
    console.log(`\nRuns where the ${key.replace("share, ", "")} share is under the ceiling: ${rows.filter((r) => r[key] < r.ceiling).length}; under half of it: ${rows.filter((r) => r[key] < r.ceiling / 2).length} of ${rows.length}.`);
  console.log();
}
