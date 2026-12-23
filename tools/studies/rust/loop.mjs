// Where agents spend and where they fail, by language, on public trajectories. An exploration: no
// expectation was written before it, so it suggests and does not decide.
//
// Usage:  node tools/studies/rust/loop.mjs DIR            the tables (one process per file of DIR)
//         node tools/studies/rust/loop.mjs --file FILE    one line of JSON per run of that file
//
// DIR holds the parquet files of nebius/SWE-rebench-leaderboard-trajectories, subset
// multilingual_2026_07 (CC BY 4.0). Offline.
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const need = createRequire(path.join(here, "..", "reading", "package.json"));
const load = (name) => import(pathToFileURL(need.resolve(name)));
const CHECK = /\b(cargo\s+(\+\S+\s+)?(check|build|test|clippy|nextest|run|insta)|go\s+(build|test|vet)|mvn|gradlew?|pytest|python3? -m (pytest|unittest)|vitest|jest|tsc|(npm|pnpm|yarn|bun)\s+(run\s+)?(test|build|typecheck|lint|check))\b/;
const text = (v) => (v == null ? "" : typeof v === "string" ? v : JSON.stringify(v));

function measure(row) {
  let t = JSON.parse(row.trajectory);
  if (typeof t === "string") t = JSON.parse(t);
  const out = { task: row.instance_id, language: row.programming_language, config: row.agent_config_id, resolved: Number(row.resolved),
    steps: t.usage?.steps, cost: t.usage?.cost_usd, seconds: t.usage?.wall_time_seconds, tokens: t.usage?.tokens, calls: 0, checks: 0, checkChars: 0, chars: 0, failedChecks: 0, codes: {}, last: null };
  const pending = [];
  for (const e of t.events) {
    if (e.type === "tool_call") { out.calls++; pending.push(CHECK.test(text(e.input))); }
    if (e.type === "tool_result") {
      const is = pending.shift() ?? false, said = text(e.content);
      out.chars += said.length;
      if (!is) continue;
      out.checks++; out.checkChars += said.length;
      const codes = said.match(/error\[E\d{4}\]/g) ?? [];
      for (const c of codes) out.codes[c.slice(6, 11)] = (out.codes[c.slice(6, 11)] ?? 0) + 1;
      const kind = codes.length || /could not compile|error: aborting/.test(said) ? "does not compile" : /test result: FAILED|panicked at/.test(said) ? "a test fails" : /test result: ok|Finished/.test(said) ? "clean" : "other";
      if (kind === "does not compile" || kind === "a test fails") out.failedChecks++;
      if (kind === "does not compile") out.noCompile = (out.noCompile ?? 0) + 1;
      out.last = kind;
    }
  }
  return out;
}

if (process.argv[2] === "--file") {
  const { asyncBufferFromFile, parquetMetadataAsync, parquetReadObjects } = await load("hyparquet");
  const { compressors } = await load("hyparquet-compressors");
  const file = await asyncBufferFromFile(process.argv[3]), metadata = await parquetMetadataAsync(file);
  const columns = ["instance_id", "programming_language", "agent_config_id", "resolved", "trajectory"];
  const total = Number(metadata.num_rows);
  for (let at = 0; at < total; at += 100)
    for (const row of await parquetReadObjects({ file, metadata, compressors, columns, rowStart: at, rowEnd: Math.min(at + 100, total) })) {
      try { process.stdout.write(JSON.stringify(measure(row)) + "\n"); } catch (error) { process.stdout.write(JSON.stringify({ bad: String(error).slice(0, 100) }) + "\n"); }
    }
} else {
  const files = fs.readdirSync(process.argv[2]).filter((f) => f.endsWith(".parquet"));
  const parts = await Promise.all(files.map((f) => new Promise((done, fail) => {
    const child = spawn(process.execPath, [fileURLToPath(import.meta.url), "--file", path.join(process.argv[2], f)], { stdio: ["ignore", "pipe", "inherit"] });
    let said = ""; child.stdout.on("data", (d) => (said += d)); child.on("close", (c) => (c ? fail(new Error(f)) : done(said)));
  })));
  const runs = parts.join("").split("\n").filter(Boolean).map((l) => JSON.parse(l)), good = runs.filter((r) => !r.bad);
  if (process.argv[3]) fs.writeFileSync(process.argv[3], good.map((r) => JSON.stringify(r)).join("\n"));
  const median = (list) => { const s = list.filter((x) => x != null).sort((a, b) => a - b); return s.length ? s[Math.floor(s.length / 2)] : NaN; };
  const pct = (a, b) => (b ? `${((100 * a) / b).toFixed(0)}%` : "-");
  console.log(`${runs.length} runs, ${runs.length - good.length} unreadable`);
  const groups = (key) => Object.entries(Object.groupBy(good, key)).sort();
  for (const config of ["opus-5", "fable-5", "sonnet-5", "claude-code", "gpt-5.6-sol", "codex"])
    for (const [language, list] of groups((r) => `${r.config === config ? r.language : ""}`)) if (language)
      console.log(config.padEnd(12), language.padEnd(11), "resolved", pct(list.filter((r) => r.resolved).length, list.length), "| medians: steps", median(list.map((r) => r.steps)), "cost", median(list.map((r) => r.cost))?.toFixed?.(2), "minutes", (median(list.map((r) => r.seconds)) / 60).toFixed(1), "checks", median(list.map((r) => r.checks)),
        "| share of calls that check", pct(list.reduce((a, r) => a + r.checks, 0), list.reduce((a, r) => a + r.calls, 0)), "of characters", pct(list.reduce((a, r) => a + r.checkChars, 0), list.reduce((a, r) => a + r.chars, 0)));
  for (const [name, pick] of [["all configurations", () => true], ["opus-5, fable-5, claude-code, gpt-5.6-sol, codex", (r) => ["opus-5", "fable-5", "claude-code", "gpt-5.6-sol", "codex"].includes(r.config)]]) {
    const rust = good.filter((r) => r.language === "rust" && pick(r)), failed = rust.filter((r) => !r.resolved), codes = {};
    for (const r of rust) for (const [c, n] of Object.entries(r.codes)) codes[c] = (codes[c] ?? 0) + n;
    console.log(`\nRust, ${name}: ${rust.length} runs, ${failed.length} not resolved`);
    console.log("  last check of the runs not resolved:", Object.fromEntries(Object.entries(Object.groupBy(failed, (r) => r.last ?? "none")).map(([k, v]) => [k, v.length])));
    console.log("  checks that do not compile, per run:", (rust.reduce((a, r) => a + (r.noCompile ?? 0), 0) / rust.length).toFixed(2), "of", (rust.reduce((a, r) => a + r.checks, 0) / rust.length).toFixed(1), "checks");
    const all = Object.values(codes).reduce((a, b) => a + b, 0);
    console.log("  codes:", Object.entries(codes).sort((a, b) => b[1] - a[1]).slice(0, 14).map(([c, n]) => `${c} ${pct(n, all)}`).join(", "));
    const tasks = Object.entries(Object.groupBy(rust, (r) => r.task)).map(([t, l]) => [t, l.filter((r) => r.resolved).length / l.length]).sort((a, b) => a[1] - b[1]);
    console.log("  by task:", tasks.map(([t, s]) => `${t} ${(100 * s).toFixed(0)}`).join(", "));
  }
}
