// Fetch the trajectories T-007 measures, at a pinned revision, into a directory outside the repository.
//
// Usage:  (cd tools/studies/reading && npm ci) && node tools/studies/reading/fetch.mjs DIR
//
// It downloads every parquet file of the subset `python_spring2026` of
// nebius/SWE-rebench-leaderboard-trajectories (CC BY 4.0) at revision REVISION, about 500 MB,
// into DIR/parquet, and checks each against the size and SHA-256 that the Hub lists for that
// revision. A file already there with the right hash is not downloaded again. It then writes
// DIR/pair.jsonl: every run of the two agent configurations of CONFIGS, resolved or not, one JSON
// object per line, sorted by configuration, task and run. It prints what it did and the counts of
// runs and resolved runs, which must match those in docs/research/data/reading/expectation.md.
//
// Network: yes (huggingface.co), and only here; every later script reads DIR/pair.jsonl.
import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import { fileURLToPath } from "node:url";
import { asyncBufferFromFile, parquetMetadataAsync, parquetReadObjects } from "hyparquet";
import { compressors } from "hyparquet-compressors";

export const DATASET = "nebius/SWE-rebench-leaderboard-trajectories";
export const REVISION = "ed7fa382d5a6bbdd1524a0fde184f76fc88982e8";
export const SUBSET = "python_spring2026";
export const CONFIGS = [
  "claude-code-cli/claude-opus-4-8/effort-xhigh",
  "swelike-py/claude-opus-4-8-xhigh-tools-2026",
];
const SMALL = ["trajectory_id", "instance_id", "repo", "agent_config_id", "run_index", "resolved", "exit_status"];

async function retrying(what, attempt) {
  for (let i = 0; ; i++) {
    try {
      return await attempt();
    } catch (error) {
      if (i === 5) throw new Error(`${what}: ${error.message}`);
      await new Promise((done) => setTimeout(done, 3000 * (i + 1)));
    }
  }
}

async function listFiles() {
  const url = `https://huggingface.co/api/datasets/${DATASET}/tree/${REVISION}/data/${SUBSET}`;
  const entries = await retrying(url, async () => {
    const answer = await fetch(url);
    if (!answer.ok) throw new Error(`HTTP ${answer.status}`);
    return answer.json();
  });
  return entries
    .filter((entry) => entry.type === "file" && entry.path.endsWith(".parquet"))
    .map((entry) => ({ path: entry.path, size: entry.size, sha256: entry.lfs.oid }))
    .sort((a, b) => a.path.localeCompare(b.path));
}

async function sha256Of(file) {
  const hash = createHash("sha256");
  await pipeline(fs.createReadStream(file), hash);
  return hash.digest("hex");
}

async function download(entry, target) {
  if (fs.existsSync(target) && fs.statSync(target).size === entry.size && (await sha256Of(target)) === entry.sha256) {
    return "present";
  }
  const url = `https://huggingface.co/datasets/${DATASET}/resolve/${REVISION}/${entry.path}`;
  const partial = `${target}.partial`;
  await retrying(url, async () => {
    const answer = await fetch(url);
    if (!answer.ok) throw new Error(`HTTP ${answer.status}`);
    await pipeline(Readable.fromWeb(answer.body), fs.createWriteStream(partial));
  });
  const size = fs.statSync(partial).size;
  const sha256 = await sha256Of(partial);
  if (size !== entry.size || sha256 !== entry.sha256) {
    throw new Error(`${entry.path}: got ${size} bytes, sha256 ${sha256}; the Hub lists ${entry.size}, ${entry.sha256}`);
  }
  fs.renameSync(partial, target);
  return "downloaded";
}

// The rows of CONFIGS in one parquet file: the small columns first, then the full rows that match.
async function rowsOf(file) {
  const buffer = await asyncBufferFromFile(file);
  const metadata = await parquetMetadataAsync(buffer);
  const small = await parquetReadObjects({ file: buffer, metadata, compressors, columns: SMALL });
  const rows = [];
  for (let index = 0; index < small.length; index++) {
    if (!CONFIGS.includes(small[index].agent_config_id)) continue;
    const [full] = await parquetReadObjects({
      file: buffer, metadata, compressors, columns: [...SMALL, "trajectory", "model_patch"],
      rowStart: index, rowEnd: index + 1,
    });
    rows.push({
      ...full,
      run_index: Number(full.run_index),
      trajectory: JSON.parse(full.trajectory),
    });
  }
  return rows;
}

async function main() {
  const dir = process.argv[2];
  if (!dir) {
    console.error("usage: node tools/studies/reading/fetch.mjs DIR   (DIR outside the repository)");
    return 2;
  }
  const into = path.resolve(dir);
  const repository = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..");
  if (into === repository || into.startsWith(repository + path.sep)) {
    console.error(`${into} is inside the repository; the raw data stays outside it`);
    return 2;
  }
  fs.mkdirSync(path.join(into, "parquet"), { recursive: true });

  const files = await listFiles();
  console.log(`${DATASET}@${REVISION}, ${SUBSET}: ${files.length} parquet files, ${files.reduce((s, f) => s + f.size, 0)} bytes`);
  const rows = [];
  for (const entry of files) {
    const target = path.join(into, "parquet", path.basename(entry.path));
    const how = await download(entry, target);
    const found = await rowsOf(target);
    rows.push(...found);
    console.log(`  ${path.basename(entry.path)}  ${how}, sha256 checked, ${found.length} rows of the pair`);
  }

  rows.sort((a, b) =>
    a.agent_config_id.localeCompare(b.agent_config_id) || a.instance_id.localeCompare(b.instance_id) || a.run_index - b.run_index);
  const out = path.join(into, "pair.jsonl");
  fs.writeFileSync(out, rows.map((row) => JSON.stringify(row)).join("\n") + "\n");
  console.log(`wrote ${out}: ${rows.length} runs`);
  for (const config of CONFIGS) {
    const mine = rows.filter((row) => row.agent_config_id === config);
    const resolved = mine.filter((row) => row.resolved === 1);
    const tasks = new Set(resolved.map((row) => row.instance_id));
    console.log(`  ${config}: ${resolved.length} of ${mine.length} runs resolved, ${tasks.size} tasks resolved at least once`);
  }
  const both = CONFIGS.map((config) => new Set(rows.filter((r) => r.agent_config_id === config && r.resolved === 1).map((r) => r.instance_id)));
  console.log(`  tasks resolved by both: ${[...both[0]].filter((task) => both[1].has(task)).length}`);
  return 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) process.exitCode = await main();
