// Draw the trajectories T-007 measures: 50 tasks resolved by both agents, one resolved run of each.
//
// Usage:  node tools/studies/reading/draw.mjs DIR [--out FILE]
//
// DIR is the directory fetch.mjs wrote. The draw is the one docs/research/data/reading/expectation.md
// fixes before any number: seed 7007, 50 of the tasks resolved by both configurations, paired.
//
// 1. The tasks resolved at least once by both configurations, sorted by name.
// 2. One generator, mulberry32 seeded with 7007, drives every choice below, in this order.
// 3. The tasks are shuffled (Fisher-Yates, from the last position down) and walked in that order.
// 4. In each task, for each configuration in the order of CONFIGS: its resolved runs, by run index,
//    and one drawn. If that run has a tool result cut by the publisher, it is replaced by one drawn
//    from the resolved runs that have none. If there are none, the task is replaced by the next.
// 5. The walk stops at 50 tasks.
//
// It prints how many runs and tasks were replaced, and with --out writes one row per run drawn.
// Offline: it reads DIR/pair.jsonl only.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { CONFIGS } from "./fetch.mjs";
import { runsIn } from "./events.mjs";

export const SEED = 7007;
export const TASKS = 50;

// mulberry32: a 32-bit generator, small enough to be checked by reading it.
export function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const cut = (run) => run.trajectory.normalization.truncated_tool_results > 0;

export function draw(runs) {
  const resolved = new Map(CONFIGS.map((config) => [config, new Map()]));
  for (const run of runs) {
    if (run.resolved !== 1 || !resolved.has(run.agent_config_id)) continue;
    const byTask = resolved.get(run.agent_config_id);
    if (!byTask.has(run.instance_id)) byTask.set(run.instance_id, []);
    byTask.get(run.instance_id).push(run);
  }
  for (const byTask of resolved.values()) for (const list of byTask.values()) list.sort((a, b) => a.run_index - b.run_index);
  const [first, ...others] = CONFIGS.map((config) => resolved.get(config));
  const tasks = [...first.keys()].filter((task) => others.every((byTask) => byTask.has(task))).sort();

  const random = mulberry32(SEED);
  const order = [...tasks];
  for (let i = order.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [order[i], order[j]] = [order[j], order[i]];
  }

  const drawn = [];
  let runsReplaced = 0, tasksReplaced = 0, taken = 0;
  for (const task of order) {
    if (taken === TASKS) break;
    const picks = [];
    for (const config of CONFIGS) {
      const candidates = resolved.get(config).get(task);
      let pick = candidates[Math.floor(random() * candidates.length)];
      let replaced = false;
      if (cut(pick)) {
        const whole = candidates.filter((run) => !cut(run));
        pick = whole.length ? whole[Math.floor(random() * whole.length)] : null;
        replaced = true;
      }
      picks.push(pick && { run: pick, replaced });
    }
    if (picks.some((p) => p === null)) { tasksReplaced++; continue; }
    runsReplaced += picks.filter((p) => p.replaced).length;
    drawn.push(...picks);
    taken++;
  }
  return { tasks, drawn, runsReplaced, tasksReplaced };
}

function main() {
  const args = process.argv.slice(2);
  const dir = args[0];
  const outAt = args.indexOf("--out");
  if (!dir || dir.startsWith("--") || (outAt >= 0 && !args[outAt + 1])) {
    console.error("usage: node tools/studies/reading/draw.mjs DIR [--out FILE]");
    return 2;
  }
  const { tasks, drawn, runsReplaced, tasksReplaced } = draw(runsIn(dir));
  console.log(`seed ${SEED}: ${tasks.length} tasks resolved by both; ${drawn.length / CONFIGS.length} drawn`);
  console.log(`runs replaced for a cut result: ${runsReplaced}; tasks replaced for having no whole run left: ${tasksReplaced}`);
  for (const config of CONFIGS) {
    console.log(`  ${config}: ${drawn.filter((d) => d.run.agent_config_id === config).length} runs`);
  }
  if (outAt >= 0) {
    const rows = drawn
      .map(({ run, replaced }) => [run.instance_id, run.agent_config_id, run.trajectory_id, run.run_index, replaced ? "yes" : "no"])
      .sort((a, b) => a[0].localeCompare(b[0]) || a[1].localeCompare(b[1]));
    const header = ["task", "configuration", "trajectory_id", "run_index", "replaced_for_cut_result"];
    fs.writeFileSync(args[outAt + 1], [header, ...rows].map((row) => row.join("\t")).join("\n") + "\n");
    console.log(`wrote ${args[outAt + 1]}: ${rows.length} rows`);
  }
  return 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) process.exitCode = main();
