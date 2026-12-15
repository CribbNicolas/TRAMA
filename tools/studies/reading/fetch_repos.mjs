// Fetch, for each task drawn, its repository at the commit the agents started from.
//
// Usage:  node tools/studies/reading/fetch_repos.mjs DIR
//
// It downloads the tasks of nebius/SWE-rebench-leaderboard (CC BY 4.0) at revision TASKS_REVISION,
// the split that holds the 110 tasks of the trajectories, checks it against the Hub's SHA-256, and
// writes DIR/tasks.jsonl (repository, base commit, reference patch) for the tasks in
// docs/research/data/reading/draw.tsv. Then, for each of those tasks, it fetches that one commit from
// GitHub into DIR/repos/TASK, without history. A repository already at the right commit is left.
//
// Network: yes (huggingface.co and github.com), and only here. DIR is the directory of fetch.mjs.
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { asyncBufferFromFile, parquetReadObjects } from "hyparquet";
import { compressors } from "hyparquet-compressors";

export const TASKS_DATASET = "nebius/SWE-rebench-leaderboard";
export const TASKS_REVISION = "34d5a58864acf91613740a09ec5d205228dcfa39";
const TASKS_FILE = "data/2026_03-00000-of-00001.parquet";

const repository = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..");
const git = (cwd, ...args) => execFileSync("git", args, { cwd, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();

async function fetchTasks(dir) {
  const listing = await (await fetch(`https://huggingface.co/api/datasets/${TASKS_DATASET}/tree/${TASKS_REVISION}/data`)).json();
  const entry = listing.find((e) => e.path === TASKS_FILE);
  const target = path.join(dir, path.basename(TASKS_FILE));
  const sha256 = () => createHash("sha256").update(fs.readFileSync(target)).digest("hex");
  if (!fs.existsSync(target) || sha256() !== entry.lfs.oid) {
    const answer = await fetch(`https://huggingface.co/datasets/${TASKS_DATASET}/resolve/${TASKS_REVISION}/${TASKS_FILE}`);
    if (!answer.ok) throw new Error(`${TASKS_FILE}: HTTP ${answer.status}`);
    fs.writeFileSync(target, Buffer.from(await answer.arrayBuffer()));
    if (sha256() !== entry.lfs.oid) throw new Error(`${TASKS_FILE}: SHA-256 differs from the Hub's ${entry.lfs.oid}`);
  }
  const file = await asyncBufferFromFile(target);
  return parquetReadObjects({ file, compressors, columns: ["instance_id", "repo", "base_commit", "patch", "FAIL_TO_PASS"] });
}

async function main() {
  const dir = process.argv[2];
  if (!dir) { console.error("usage: node tools/studies/reading/fetch_repos.mjs DIR"); return 2; }
  const into = path.resolve(dir);
  if (into === repository || into.startsWith(repository + path.sep)) { console.error(`${into} is inside the repository`); return 2; }
  const drawn = new Set(fs.readFileSync(path.join(repository, "docs/research/data/reading/draw.tsv"), "utf8")
    .trim().split("\n").slice(1).map((line) => line.split("\t")[0]));

  const tasks = (await fetchTasks(into)).filter((t) => drawn.has(t.instance_id)).sort((a, b) => a.instance_id.localeCompare(b.instance_id));
  if (tasks.length !== drawn.size) throw new Error(`found ${tasks.length} of the ${drawn.size} tasks drawn`);
  fs.writeFileSync(path.join(into, "tasks.jsonl"), tasks.map((t) => JSON.stringify(t)).join("\n") + "\n");
  console.log(`${TASKS_DATASET}@${TASKS_REVISION}: ${tasks.length} tasks drawn, written to ${path.join(into, "tasks.jsonl")}`);

  for (const task of tasks) {
    const at = path.join(into, "repos", task.instance_id);
    let how = "present";
    const head = fs.existsSync(path.join(at, ".git")) ? (() => { try { return git(at, "rev-parse", "HEAD"); } catch { return ""; } })() : "";
    if (head !== task.base_commit) {
      fs.rmSync(at, { recursive: true, force: true });
      fs.mkdirSync(at, { recursive: true });
      git(at, "init", "-q");
      git(at, "remote", "add", "origin", `https://github.com/${task.repo}.git`);
      for (let attempt = 0; ; attempt++) {
        try { git(at, "fetch", "-q", "--depth", "1", "origin", task.base_commit); break; }
        catch (error) { if (attempt === 3) throw error; }
      }
      git(at, "-c", "advice.detachedHead=false", "checkout", "-q", "FETCH_HEAD");
      how = "fetched";
    }
    console.log(`  ${task.instance_id}  ${task.repo}@${task.base_commit.slice(0, 12)}  ${how}`);
  }
  return 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) process.exitCode = await main();
