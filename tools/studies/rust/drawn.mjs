// The failed runs T-030 replays: at most four of each task, drawn with a generator seeded with 3030.
//
// Usage:  node tools/studies/rust/drawn.mjs DIR OUT.json
//
// DIR as in loop.mjs. OUT gets, for each run drawn: its task, configuration, index, patch, the issue as
// the agent had it, and `stands`, how many failures of the task it stands for. Offline.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath, pathToFileURL } from "node:url";
import { mulberry32 } from "../reading/draw.mjs";

const need = createRequire(path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "reading", "package.json"));
const { asyncBufferFromFile, parquetMetadataAsync, parquetReadObjects } = await import(pathToFileURL(need.resolve("hyparquet")));
const { compressors } = await import(pathToFileURL(need.resolve("hyparquet-compressors")));
const FRONTIER = ["claude-code", "codex", "fable-5", "gpt-5.6-sol", "opus-5"];
const [dir, out] = process.argv.slice(2);

const failed = (await Promise.all(fs.readdirSync(dir).filter((f) => f.endsWith(".parquet")).sort().map(async (name) => {
  const file = await asyncBufferFromFile(path.join(dir, name)), metadata = await parquetMetadataAsync(file);
  const rows = await parquetReadObjects({ file, metadata, compressors, columns: ["instance_id", "programming_language", "agent_config_id", "run_index", "resolved"] });
  return rows.flatMap((r, at) => (r.programming_language === "rust" && !Number(r.resolved) && FRONTIER.includes(r.agent_config_id)
    ? [{ file, metadata, at, task: r.instance_id, config: r.agent_config_id, index: Number(r.run_index) }] : []));
}))).flat();

const random = mulberry32(3030), drawn = [];
for (const task of [...new Set(failed.map((r) => r.task))].sort()) {
  const list = failed.filter((r) => r.task === task).sort((a, b) => a.config.localeCompare(b.config) || a.index - b.index), all = list.length;
  for (let i = list.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [list[i], list[j]] = [list[j], list[i]]; }
  for (const r of list.slice(0, 4)) {
    const [row] = await parquetReadObjects({ file: r.file, metadata: r.metadata, compressors, rowStart: r.at, rowEnd: r.at + 1, columns: ["trajectory", "model_patch"] });
    const parse = (v) => { let x = JSON.parse(v); return typeof x === "string" ? JSON.parse(x) : x; };
    const patch = row.model_patch.startsWith('"') ? JSON.parse(row.model_patch) : row.model_patch;
    const user = parse(row.trajectory).prompts.filter((p) => p.role === "user").map((p) => p.content).join("\n");
    drawn.push({ id: `${task}/${r.config}/${r.index}`, task, config: r.config, stands: all / Math.min(4, all), patch, issue: user });
  }
}
fs.writeFileSync(out, JSON.stringify(drawn, null, 1));
console.log(`${failed.length} failed runs in ${new Set(failed.map((r) => r.task)).size} tasks; ${drawn.length} drawn`);
