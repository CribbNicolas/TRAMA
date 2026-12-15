// What the drawn trajectories read, and where it went: the part of T-007 that needs no "needed".
//
// Usage:  node tools/studies/reading/read.mjs DIR [--out FILE]
//
// DIR is the directory fetch.mjs wrote; the runs are those draw.mjs draws. For each run, from its
// table of events (events.mjs):
//   read          o200k_base tokens of every tool result except the kind `other` (submit, cd, echo,
//                 a failed Read, an error of the scaffold): views, searches, command output, mixed
//                 commands, and what edits printed back
//   token_turns   each of those tokens counted once for every step after the one that read it
//   one column per kind, and `reread`: the tokens of lines of a file shown again (they overlap the kinds)
// It prints, per configuration, the median, the quartiles and the range across runs of read, of
// token-turns, of each kind's share of read and of the share read again; then the two configurations
// compared task by task. With --out it writes one row per run. Offline.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { CONFIGS } from "./fetch.mjs";
import { eventsOf, rootOf, runsIn } from "./events.mjs";
import { draw } from "./draw.mjs";

export const KINDS = ["view", "search", "run", "mixed", "edit"];

export function readOf(run) {
  const { rows, turns } = eventsOf(run.trajectory, rootOf(run));
  const counted = rows.filter((row) => row.kind !== "other");
  const row = {
    task: run.instance_id, configuration: run.agent_config_id, trajectory_id: run.trajectory_id,
    steps: turns, results: rows.length,
    read: counted.reduce((sum, r) => sum + r.tokens, 0),
    token_turns: counted.reduce((sum, r) => sum + r.tokens * r.later, 0),
  };
  for (const kind of KINDS) row[kind] = counted.filter((r) => r.kind === kind).reduce((sum, r) => sum + r.tokens, 0);
  row.reread = counted.reduce((sum, r) => sum + r.reread, 0);
  row.other = rows.filter((r) => r.kind === "other").reduce((sum, r) => sum + r.tokens, 0);
  return row;
}

// The value at a fraction of the sorted list, by linear interpolation between neighbours.
export function quantile(values, q) {
  const sorted = [...values].sort((a, b) => a - b);
  const at = (sorted.length - 1) * q;
  const low = Math.floor(at), high = Math.ceil(at);
  return sorted[low] + (sorted[high] - sorted[low]) * (at - low);
}

const COLUMNS = ["task", "configuration", "trajectory_id", "steps", "results", "read", "token_turns", ...KINDS, "reread", "other"];

function main() {
  const args = process.argv.slice(2);
  const dir = args[0];
  const outAt = args.indexOf("--out");
  if (!dir || dir.startsWith("--") || (outAt >= 0 && !args[outAt + 1])) {
    console.error("usage: node tools/studies/reading/read.mjs DIR [--out FILE]");
    return 2;
  }
  const { drawn } = draw(runsIn(dir));
  const rows = drawn.map(({ run }) => readOf(run))
    .sort((a, b) => a.task.localeCompare(b.task) || a.configuration.localeCompare(b.configuration));

  const describe = (values, percent) => {
    const f = (v) => (percent ? `${(100 * v).toFixed(1)}%` : String(Math.round(v)));
    return `median ${f(quantile(values, 0.5))}, quartiles ${f(quantile(values, 0.25))} to ${f(quantile(values, 0.75))}, range ${f(Math.min(...values))} to ${f(Math.max(...values))}`;
  };
  for (const config of CONFIGS) {
    const mine = rows.filter((r) => r.configuration === config);
    console.log(`${config}: ${mine.length} runs`);
    console.log(`  steps        ${describe(mine.map((r) => r.steps))}`);
    console.log(`  read         ${describe(mine.map((r) => r.read))} tokens`);
    console.log(`  token-turns  ${describe(mine.map((r) => r.token_turns))}`);
    for (const kind of [...KINDS, "reread"]) {
      console.log(`  ${kind.padEnd(12)} ${describe(mine.map((r) => r[kind] / r.read), true)} of read`);
    }
    const total = mine.reduce((sum, r) => sum + r.read, 0);
    console.log(`  over all its runs together: ${[...KINDS, "reread"].map((k) => `${k} ${(100 * mine.reduce((s, r) => s + r[k], 0) / total).toFixed(1)}%`).join(", ")}`);
  }
  const pairs = [...new Set(rows.map((r) => r.task))].map((task) => CONFIGS.map((c) => rows.find((r) => r.task === task && r.configuration === c)));
  const [a, b] = CONFIGS.map((c) => c.split("/")[0]);
  console.log(`paired by task: ${a} reads more than ${b} in ${pairs.filter(([x, y]) => x.read > y.read).length} of ${pairs.length}, ` +
    `has more token-turns in ${pairs.filter(([x, y]) => x.token_turns > y.token_turns).length}; ` +
    `median of its read over ${b}'s ${quantile(pairs.map(([x, y]) => x.read / y.read), 0.5).toFixed(2)}`);
  console.log(`runs whose command output is larger than their code viewed: ${rows.filter((r) => r.run > r.view).length} of ${rows.length}`);
  console.log(`tokens of results not counted as read (other), over all runs: ${rows.reduce((sum, r) => sum + r.other, 0)}`);
  if (outAt >= 0) {
    fs.writeFileSync(args[outAt + 1], [COLUMNS, ...rows.map((r) => COLUMNS.map((c) => r[c]))].map((row) => row.join("\t")).join("\n") + "\n");
    console.log(`wrote ${args[outAt + 1]}: ${rows.length} rows`);
  }
  return 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) process.exitCode = main();
