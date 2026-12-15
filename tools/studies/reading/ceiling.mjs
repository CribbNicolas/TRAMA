// Needed, and the ceilings: the last part of T-007's measurement.
//
// Usage:  node tools/studies/reading/ceiling.mjs DIR [--out FILE]
//         node tools/studies/reading/ceiling.mjs DIR --run TRAJECTORY_ID    what was needed, item by item
//
// DIR is the directory of fetch.mjs and fetch_repos.mjs. For each run that draw.mjs draws:
//   read, token_turns   as read.mjs counts them
//   needed              the tokens of what needed.py lists for the agent's own final change, in the
//                       task's repository at its starting commit, plus the output of the agent's last
//                       run of the tests cut to its failures (its summary line when nothing failed;
//                       for a run sent to the background, the output the agent last read of it)
//   needed_token_turns  the code needed counted as shown at the first step, so once for every step
//                       after it; the test output at the step of that last run
//   ceiling_tokens = 1 - needed / read;  ceiling_token_turns = 1 - needed_token_turns / token_turns
// It prints, per configuration, the median, quartiles and range of each and how many runs fall below
// the expectation's thresholds; the two configurations paired by task; and what the rule of
// docs/research/data/reading/expectation.md says of the medians by token-turns. Offline.
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { CONFIGS } from "./fetch.mjs";
import { eventsOf, rootOf, runsIn, tokens } from "./events.mjs";
import { draw } from "./draw.mjs";
import { quantile, readOf } from "./read.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const TESTS = /\b(pytest|py\.test|tox|nox|unittest|manage\.py test)\b/;
const ROLES = ["edited", "referenced", "caller", "other file"];

// The output of a test run, cut to its failures: pytest's FAILURES or ERRORS section to the end, or
// unittest's first FAIL: or ERROR: to the end. When there is none, the summary line of the run (the
// last one that counts tests passed or failed), or failing that the last line that is not empty.
const SUMMARY = /\b\d+ (passed|failed|errors?|skipped|deselected)\b|no tests ran|^Ran \d+ tests?|^(OK|FAILED)\b/;
export function failures(text) {
  const lines = text.split("\n");
  const start = lines.findIndex((line) => /^=+ (FAILURES|ERRORS) =+$/.test(line) || /^(FAIL|ERROR): /.test(line));
  if (start >= 0) return lines.slice(start).join("\n");
  const reversed = [...lines].reverse();
  return reversed.find((line) => SUMMARY.test(line)) ?? reversed.find((line) => line.trim()) ?? "";
}

function neededOf(run, dir) {
  const repo = path.join(dir, "repos", run.instance_id);
  const patches = path.join(dir, "patches");
  fs.mkdirSync(patches, { recursive: true });
  const patch = path.join(patches, `${run.trajectory_id}.diff`);
  fs.writeFileSync(patch, run.model_patch);
  const answer = JSON.parse(execFileSync("python3", ["-I", path.join(here, "needed.py"), repo, patch], { encoding: "utf8", maxBuffer: 1 << 28 }));
  for (const item of answer.items) item.tokens = tokens(item.text);
  return answer;
}

export function ceilingOf(run, dir) {
  const read = readOf(run);
  const { rows, turns } = eventsOf(run.trajectory, rootOf(run));
  const needed = neededOf(run, dir);
  const byRole = Object.fromEntries(ROLES.map((role) => [role, needed.items.filter((i) => i.role === role).reduce((s, i) => s + i.tokens, 0)]));
  const code = Object.values(byRole).reduce((a, b) => a + b, 0);
  // The last run of the tests. One sent to the background (Claude Code) answers with an identifier;
  // its output is what the agent read last from that command's output file.
  let last = rows.filter((r) => ["run", "mixed"].includes(r.kind) && TESTS.test(String(r.command))).at(-1);
  const contentAt = (row) => { const e = row && run.trajectory.events.find((x) => x.seq === row.seq); return e ? e.content ?? e.error ?? "" : ""; };
  const background = /running in background with ID: (\w+)/.exec(contentAt(last));
  if (background) {
    const output = rows.filter((r) => r.seq > last.seq && ["run", "mixed"].includes(r.kind) && String(r.command).includes(`${background[1]}.output`)).at(-1);
    if (output) last = output;
  }
  const testText = last ? failures(contentAt(last)) : "";
  const testTokens = tokens(testText);
  const total = code + testTokens;
  const totalTurns = code * (turns - 1) + testTokens * (last ? last.later : 0);
  return {
    task: run.instance_id, configuration: run.agent_config_id, trajectory_id: run.trajectory_id,
    read: read.read, token_turns: read.token_turns,
    needed: total, needed_edited: byRole.edited, needed_referenced: byRole.referenced, needed_callers: byRole.caller,
    needed_other_files: byRole["other file"], needed_tests: testTokens, needed_token_turns: totalTurns,
    ceiling_tokens: (1 - total / read.read).toFixed(4), ceiling_token_turns: (1 - totalTurns / read.token_turns).toFixed(4),
    items: needed.items.length, signatures_changed: needed.signatures_changed.length, unreadable: needed.unreadable.length,
    detail: { needed, testText, last },
  };
}

const COLUMNS = ["task", "configuration", "trajectory_id", "read", "token_turns", "needed", "needed_edited", "needed_referenced",
  "needed_callers", "needed_other_files", "needed_tests", "needed_token_turns", "ceiling_tokens", "ceiling_token_turns",
  "items", "signatures_changed", "unreadable"];

function verdict(a, b) {
  const side = (v) => (v < 0.25 ? "below" : v > 0.5 ? "above" : "between");
  if (side(a) === "below" && side(b) === "below") return "below 25% for both: the tool surface is a side matter";
  if (side(a) === "above" && side(b) === "above") return "above 50% for both: the tool surface is the main work of stage 1";
  return "between, or on different sides: the surface shares stage 1 with the checker and the loop";
}

function main() {
  const args = process.argv.slice(2);
  const dir = args[0];
  const flagAt = (flag) => args.indexOf(flag);
  if (!dir || dir.startsWith("--") || (flagAt("--out") >= 0 && !args[flagAt("--out") + 1]) || (flagAt("--run") >= 0 && !args[flagAt("--run") + 1])) {
    console.error("usage: node tools/studies/reading/ceiling.mjs DIR [--out FILE | --run TRAJECTORY_ID]");
    return 2;
  }
  const { drawn } = draw(runsIn(dir));
  if (flagAt("--run") >= 0) {
    const id = args[flagAt("--run") + 1];
    const found = drawn.find(({ run }) => run.trajectory_id === id);
    if (!found) { console.error(`${id} is not among the runs drawn`); return 1; }
    const row = ceilingOf(found.run, dir);
    console.log(`${row.trajectory_id}  ${row.configuration}  ${row.task}`);
    console.log(`read ${row.read}, needed ${row.needed}; token-turns ${row.token_turns} against ${row.needed_token_turns}; ceilings ${row.ceiling_tokens} and ${row.ceiling_token_turns}`);
    console.log(`signatures changed: ${row.detail.needed.signatures_changed.join(", ") || "none"}; unreadable: ${row.detail.needed.unreadable.join(", ") || "none"}`);
    for (const item of row.detail.needed.items) console.log(`  ${item.role.padEnd(10)} ${String(item.tokens).padStart(6)}  ${item.file}:${item.line} ${item.name}`);
    console.log(`  tests      ${String(row.needed_tests).padStart(6)}  seq ${row.detail.last?.seq ?? "-"}: ${JSON.stringify(row.detail.testText.slice(0, 160))}`);
    return 0;
  }
  const rows = drawn.map(({ run }) => ceilingOf(run, dir))
    .sort((a, b) => a.task.localeCompare(b.task) || a.configuration.localeCompare(b.configuration));
  const describe = (values, percent) => {
    const f = (v) => (percent ? `${(100 * v).toFixed(1)}%` : String(Math.round(v)));
    return `median ${f(quantile(values, 0.5))}, quartiles ${f(quantile(values, 0.25))} to ${f(quantile(values, 0.75))}, range ${f(Math.min(...values))} to ${f(Math.max(...values))}`;
  };
  const medians = [];
  for (const config of CONFIGS) {
    const mine = rows.filter((r) => r.configuration === config);
    console.log(`${config}: ${mine.length} runs`);
    console.log(`  needed               ${describe(mine.map((r) => r.needed))} tokens`);
    for (const part of ["needed_edited", "needed_referenced", "needed_callers", "needed_other_files", "needed_tests"]) {
      console.log(`    ${part.slice(7).padEnd(18)} ${describe(mine.map((r) => r[part]))}`);
    }
    console.log(`  ceiling, tokens      ${describe(mine.map((r) => Number(r.ceiling_tokens)), true)}`);
    console.log(`  ceiling, token-turns ${describe(mine.map((r) => Number(r.ceiling_token_turns)), true)}`);
    console.log(`  runs with a part of the change not read as Python: ${mine.filter((r) => r.unreadable).length}; needing more than they read: ${mine.filter((r) => r.needed > r.read).length}`);
    const testFile = /(^|\/)(tests?|testing)\/|(^|\/)test_[^/]*\.py$|_test\.py$|(^|\/)conftest\.py$/;
    const touchTests = drawn.filter(({ run }) => run.agent_config_id === config
      && String(run.model_patch ?? "").split("\n").some((l) => l.startsWith("diff --git ") && testFile.test(l.split(" b/").at(-1)))).length;
    console.log(`  runs whose change touches a test file: ${touchTests}`);
    const below = (limit) => mine.filter((r) => Number(r.ceiling_token_turns) < limit).length;
    console.log(`  runs whose ceiling by token-turns is below 25%: ${below(0.25)}; below 50%: ${below(0.5)}`);
    medians.push(quantile(mine.map((r) => Number(r.ceiling_token_turns)), 0.5));
  }
  const byTask = new Map();
  for (const r of rows) byTask.set(r.task, { ...byTask.get(r.task), [r.configuration]: Number(r.ceiling_token_turns) });
  const pairs = [...byTask.values()].filter((p) => CONFIGS.every((c) => c in p));
  console.log(`paired by task, the ceiling by token-turns of ${CONFIGS[0]} is lower in ${pairs.filter((p) => p[CONFIGS[0]] < p[CONFIGS[1]]).length} of ${pairs.length} tasks; median difference ${(100 * quantile(pairs.map((p) => p[CONFIGS[0]] - p[CONFIGS[1]]), 0.5)).toFixed(1)} points`);
  console.log(`the rule, on the medians by token-turns: ${verdict(...medians)}`);
  if (flagAt("--out") >= 0) {
    const out = args[flagAt("--out") + 1];
    fs.writeFileSync(out, [COLUMNS, ...rows.map((r) => COLUMNS.map((c) => r[c]))].map((row) => row.join("\t")).join("\n") + "\n");
    console.log(`wrote ${out}: ${rows.length} rows`);
  }
  return 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) process.exitCode = main();
