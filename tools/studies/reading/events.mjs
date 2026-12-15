// Turn one trajectory into a table of events: what each tool result put into the context.
//
// Usage:  node tools/studies/reading/events.mjs DIR --run TRAJECTORY_ID   one run, for a check by hand
//         node tools/studies/reading/events.mjs DIR --survey              every run in DIR/pair.jsonl
//
// DIR is the directory fetch.mjs wrote. One row per tool result, with these columns:
//   seq      the event's position in the trajectory
//   turn     the step of the model that called the tool. A step is one response of the model: it
//            starts at the first event of the assistant after a tool result, so parallel calls share
//            one. `later` is how many steps come after it: how many times its tokens are sent again
//   tool     the tool, and for a shell command its first program that is not cd, echo and the like
//   kind     view (the text of a file shown), search (searches and listings), run (the output of a
//            command, a background command's output file included), edit (what an edit printed
//            back), mixed (one shell command whose parts are of different kinds), other (nothing
//            read: submit, cd, a failed Read, an error of the scaffold itself)
//   file     for a view or an edit of one file, its path relative to the repository root
//   first, last   the lines of that file shown, when the output says or the command implies them
//   tokens   o200k_base tokens of the result as the model received it (js-tiktoken)
//   reread   the tokens of those lines whose text had already been shown for the same file,
//            counted with multiplicity
//
// --survey prints, per configuration, the checks of the steps against what the agents report,
// the share of each kind, and the commands the rules sort as mixed. It is a check of the rules over
// every run, resolved or not; the study's figures come from the runs drawn.
//
// Offline: it reads DIR/pair.jsonl only. The rules are in classify() and viewOf(); T-007 says why.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { getEncoding } from "js-tiktoken";

const encoding = getEncoding("o200k_base");
export const tokens = (text) => (text ? encoding.encode(text, [], []).length : 0);

// ---- Shell commands -------------------------------------------------------------------------

// Split a shell command into pipelines of commands of words. Quotes are removed, here-documents
// skipped, $( ) and backquotes kept inside their word. `>` and `>>` targets are kept per command.
export function parseShell(source) {
  const pipelines = [[]];
  let words = [], word = null, writes = [], pendingHeredocs = [], redirect = null;
  const endWord = () => {
    if (word === null) return;
    if (redirect) { if (redirect === ">") writes.push(word); redirect = null; }
    else words.push(word);
    word = null;
  };
  const endCommand = () => {
    endWord();
    if (words.length || writes.length) pipelines.at(-1).push({ words, writes });
    words = []; writes = [];
  };
  const endPipeline = () => { endCommand(); if (pipelines.at(-1).length) pipelines.push([]); };
  for (let i = 0; i < source.length; i++) {
    const c = source[i];
    const next = source[i + 1];
    if (c === "\\" && next !== undefined) { word = (word ?? "") + (next === "\n" ? "" : next); i++; continue; }
    if (c === "'") { const end = source.indexOf("'", i + 1); const stop = end < 0 ? source.length : end; word = (word ?? "") + source.slice(i + 1, stop); i = stop; continue; }
    if (c === '"') {
      let j = i + 1, text = "";
      while (j < source.length && source[j] !== '"') { if (source[j] === "\\" && j + 1 < source.length) { text += source[j + 1]; j += 2; } else text += source[j++]; }
      word = (word ?? "") + text; i = j; continue;
    }
    if (c === "$" && next === "(") {
      let depth = 0, j = i + 1;
      for (; j < source.length; j++) { if (source[j] === "(") depth++; else if (source[j] === ")" && --depth === 0) break; }
      word = (word ?? "") + source.slice(i, j + 1); i = j; continue;
    }
    if (c === "`") { const end = source.indexOf("`", i + 1); const stop = end < 0 ? source.length : end; word = (word ?? "") + source.slice(i, stop + 1); i = stop; continue; }
    if (c === "<" && next === "<" && source[i + 2] !== "<") {
      endWord();
      let j = i + 2;
      if (source[j] === "-") j++;
      while (source[j] === " ") j++;
      const match = /^(['"]?)([A-Za-z_][A-Za-z0-9_]*)\1/.exec(source.slice(j));
      if (match) { pendingHeredocs.push(match[2]); i = j + match[0].length - 1; } else i = j - 1;
      continue;
    }
    if (c === "\n") {
      endPipeline();
      for (const delimiter of pendingHeredocs) {
        let j = i + 1;
        for (;;) {
          const end = source.indexOf("\n", j);
          const line = source.slice(j, end < 0 ? source.length : end);
          j = end < 0 ? source.length : end + 1;
          if (line.trim() === delimiter || j >= source.length) break;
        }
        i = j - 1;
      }
      pendingHeredocs = [];
      continue;
    }
    if (c === ">" || (c === "&" && next === ">")) {
      if (word !== null && /^[0-9]+$/.test(word)) word = null; // the descriptor of 2>, not a word
      endWord();
      let j = c === "&" ? i + 1 : i;
      j++;
      if (source[j] === ">") j++;
      if (source[j] === "&") { j++; while (/[0-9-]/.test(source[j] ?? "")) j++; i = j - 1; continue; }
      redirect = ">"; i = j - 1; continue;
    }
    if (c === "<") { endWord(); redirect = "<"; continue; }
    if (c === "|" && next === "|") { endPipeline(); i++; continue; }
    if (c === "|") { endCommand(); if (next === "&") i++; continue; }
    if (c === "&" && next === "&") { endPipeline(); i++; continue; }
    if (c === ";" || c === "&") { endPipeline(); continue; }
    if (c === ")" || ((c === "(" || c === "{" || c === "}") && word === null)) { endPipeline(); continue; }
    if (c === " " || c === "\t") { endWord(); continue; }
    word = (word ?? "") + c;
  }
  endPipeline();
  return pipelines.filter((pipeline) => pipeline.length);
}

const NEUTRAL = new Set(["cd", "echo", "printf", "export", "set", "unset", "true", "false", "sleep", "clear",
  "source", ".", "alias", "pushd", "popd", "pwd", "exit", "wait", ":", "fi", "done", "if", "for", "while", "esac", "case"]);
const FILTERS = new Set(["head", "tail", "sed", "awk", "sort", "uniq", "wc", "cut", "tr", "nl", "column", "less",
  "more", "cat", "tee", "grep", "egrep", "fgrep", "rg", "fold", "fmt", "rev", "jq", "xxd", "od", "expand"]);
const VIEW = new Set(["cat", "head", "tail", "nl", "less", "more", "bat", "awk", "open", "goto", "scroll_up", "scroll_down"]);
const SEARCH = new Set(["grep", "egrep", "fgrep", "rg", "ag", "ack", "find", "fd", "ls", "tree", "du", "wc", "file",
  "stat", "locate", "search_file", "search_dir", "find_file", "realpath", "readlink", "which", "type"]);
const SILENT_EDIT = new Set(["rm", "mv", "cp", "mkdir", "touch", "chmod", "ln", "rmdir", "tar", "unzip", "gunzip"]);
const EDIT = new Set(["edit", "replace", "create", "patch", ...SILENT_EDIT]);
const WRAPPERS = new Set(["sudo", "env", "time", "nice", "command", "nohup", "builtin", "exec", "do", "then", "else", "!"]);

function program(words) {
  let i = 0;
  for (;;) {
    const w = words[i];
    if (w === undefined) return { name: "", args: [] };
    if (/^[A-Za-z_][A-Za-z0-9_]*=/.test(w)) { i++; continue; }
    if (WRAPPERS.has(w)) { i++; continue; }
    if (w === "timeout") { i += 2; while (words[i]?.startsWith("-")) i++; continue; }
    if (w === "xargs") { i++; while (words[i]?.startsWith("-")) i += /^-[IdnLPs]$/.test(words[i]) ? 2 : 1; continue; }
    return { name: path.basename(w), args: words.slice(i + 1) };
  }
}

// The kind of one command, by its program and arguments.
function kindOfCommand({ words, writes }) {
  const { name, args } = program(words);
  const writesFile = writes.some((target) => target !== "/dev/null");
  if (!name) return writesFile ? "edit-silent" : "neutral";
  if (name === "git") {
    const sub = args.find((a) => !a.startsWith("-") && !/^[a-z.]+=/.test(a)) ?? "";
    if (["diff", "show", "blame"].includes(sub)) return "view";
    if (["status", "grep", "ls-files", "log"].includes(sub)) return "search";
    if (["checkout", "restore", "stash", "reset", "apply", "add", "commit", "rm", "mv", "clean"].includes(sub)) return "edit-silent";
    return "run";
  }
  if (name === "sed") return args.some((a) => /^-[a-zA-Z]*i/.test(a) || a.startsWith("--in-place")) ? "edit-silent" : "view";
  if (name === "submit") return "other";
  if (NEUTRAL.has(name)) return writesFile ? "edit-silent" : "neutral";
  if (VIEW.has(name)) {
    if (name === "cat" && !args.some((a) => !a.startsWith("-"))) return writesFile ? "edit-silent" : "neutral";
    return writesFile ? "edit-silent" : "view";
  }
  if (SEARCH.has(name)) return "search";
  if (SILENT_EDIT.has(name) || name === "tee") return "edit-silent";
  if (EDIT.has(name)) return "edit";
  return "run";
}

// The kind of a pipeline: the first command, unless a later one is not a mere filter.
function kindOfPipeline(pipeline) {
  const kinds = [kindOfCommand(pipeline[0])];
  for (const command of pipeline.slice(1)) {
    const { name } = program(command.words);
    if (FILTERS.has(name)) {
      if (["grep", "egrep", "fgrep", "rg"].includes(name) && kinds[0] === "view") kinds.push("search");
      if (command.writes.some((t) => t !== "/dev/null") && kinds[0] !== "run") kinds.push("edit-silent");
      continue;
    }
    kinds.push(kindOfCommand(command));
  }
  if (kinds.includes("run")) return "run";
  if (kinds.includes("search")) return "search";
  return kinds.find((k) => k !== "neutral") ?? "neutral";
}

// The kind of a whole shell command. A silent edit (rm, sed -i, a redirect into a file) prints
// little and does not decide the kind when something else is there.
// The publisher replaces the home directory with "<home>", which a shell would read as a redirect.
export function classify(command) {
  const pipelines = parseShell(command.replaceAll("<home>", "~"));
  const kinds = new Set(pipelines.map(kindOfPipeline));
  kinds.delete("neutral");
  if (kinds.size > 1) kinds.delete("edit-silent");
  if (kinds.size === 0) return { kind: "other", pipelines };
  if (kinds.size > 1) return { kind: "mixed", pipelines };
  const [kind] = kinds;
  return { kind: kind === "edit-silent" ? "edit" : kind, pipelines };
}

// ---- What a view shows ----------------------------------------------------------------------

// Paths inside the repository are made relative to its root; others stay as they are.
const relative = (file, root) => {
  if (!file) return null;
  if (file === root || file.startsWith(root + "/")) return file.slice(root.length + 1) || null;
  return file.replace(/^\.\//, "");
};

// Split numbered output ("12\tcode" or "12:code", by the pattern given) into line numbers and texts.
function numbered(content, pattern) {
  const lines = [];
  for (const line of content.split("\n")) {
    const m = pattern.exec(line);
    if (m) lines.push({ n: Number(m[1]), text: m[2] });
  }
  return lines;
}

const plain = (content) => content.replace(/\n$/, "").split("\n").map((text, i) => ({ n: i + 1, text }));

// For a result that shows one file: the file, and its lines with numbers when they are known.
function viewOf(call, content, kind, root) {
  const window = /^\[File: (.+?) \(\d+ lines total\)\]/m.exec(content);
  if (window) return { file: relative(window[1], root), lines: numbered(content, /^(\d+):(.*)$/), numbered: true };
  if (call.tool === "Read") return { file: relative(call.input.file_path, root), lines: numbered(content, /^\s*(\d+)\t(.*)$/), numbered: true };
  if (kind !== "view" || !call.command) return null;
  const commands = call.pipelines.flat().filter((c) => !NEUTRAL.has(program(c.words).name));
  const views = commands.filter((c) => VIEW.has(program(c.words).name) || program(c.words).name === "sed");
  if (views.length !== 1 || commands.length !== 1) return null;
  const { name, args } = program(views[0].words);
  const files = args.filter((a, i) => !a.startsWith("-") && !(name === "sed" && i === args.findIndex((x) => !x.startsWith("-")))
    && !(["head", "tail"].includes(name) && /^-n$/.test(args[i - 1] ?? "")) && !(name === "awk" && i === args.findIndex((x) => !x.startsWith("-"))));
  if (files.length !== 1) return null;
  const numberedFlag = name === "nl" || (name === "cat" && args.includes("-n"));
  let lines = numberedFlag ? numbered(content, /^\s*(\d+)\t(.*)$/) : plain(content);
  let known = true;
  if (name === "sed") {
    const range = /^(\d+)(?:,(\d+))?p$/.exec(args.find((a) => !a.startsWith("-")) ?? "");
    if (range && args.includes("-n")) lines = lines.map((l, i) => ({ n: Number(range[1]) + i, text: l.text }));
    else known = false;
  } else if (["tail", "awk", "less", "more"].includes(name)) known = false;
  return { file: relative(files[0], root), lines, numbered: known };
}

// ---- One trajectory -------------------------------------------------------------------------

// A final_message is a step of its own in swelike-py, which writes one after its last tool result.
// Claude Code writes it after attempt_end with the text of its last message again; that one is not.
const ASSISTANT = new Set(["assistant_message", "assistant_analysis", "tool_call", "final_message"]);

// What the model received from a result. A failed shell command in swelike-py has no content,
// only an error that quotes its output; other errors of that scaffold are its own messages.
function received(event) {
  if (event.content !== undefined && event.content !== null) return { text: event.content, scaffold: false };
  const error = event.error ?? "";
  const output = /'output': (['"])([\s\S]*)\1\}$/.exec(error);
  if (output) {
    const text = output[2].replace(/\\(n|t|'|"|\\)/g, (_, c) => ({ n: "\n", t: "\t" }[c] ?? c));
    return { text, scaffold: false };
  }
  return { text: error, scaffold: true };
}

// A Read of the file where Claude Code keeps the output of a command run in the background.
const backgroundOutput = (file) => /\/tasks\/[^/]+\.output$/.test(file ?? "");

// root: the repository's directory in the agent's container, "/" and the repository's name.
export function eventsOf(trajectory, root) {
  const calls = new Map();
  const turnAt = new Map();
  let turn = 0, previousAssistant = false, previousType = null;
  for (const event of trajectory.events) {
    const assistant = ASSISTANT.has(event.type) && !(event.type === "final_message" && previousType === "attempt_end");
    previousType = event.type;
    if (assistant && !previousAssistant) turn++;
    previousAssistant = assistant;
    turnAt.set(event.seq, turn);
    if (event.type === "tool_call") calls.set(event.tool_call_id, { ...event, turn });
  }
  const turns = turn;
  const seen = new Map(); // file -> Map(text -> times shown so far)
  const rows = [];
  for (const event of trajectory.events) {
    if (event.type !== "tool_result") continue;
    // A result with no call: swelike-py refusing several calls in one step.
    const call = calls.get(event.tool_call_id) ?? { tool: "(none)", input: {}, turn: turnAt.get(event.seq) };
    const { text: content, scaffold } = received(event);
    const command = typeof call.input?.command === "string" ? call.input.command : undefined;
    const shell = call.tool === "Bash" || (trajectory.participant?.scaffold === "swelike-py" && command !== undefined);
    let kind, label = call.tool;
    if (scaffold) {
      kind = "other";
    } else if (shell) {
      const { kind: k, pipelines } = classify(command);
      Object.assign(call, { command, pipelines });
      kind = k;
      const first = pipelines.flat().map((c) => program(c.words).name).find((n) => n && !NEUTRAL.has(n));
      label = `${call.tool}:${first ?? ""}`;
    } else if (call.tool === "Read") {
      kind = !call.input?.file_path || event.status === "error" ? "other" : backgroundOutput(call.input.file_path) ? "run" : "view";
    } else {
      kind = { Grep: "search", Glob: "search", Edit: "edit", Write: "edit", MultiEdit: "edit", NotebookEdit: "edit", Monitor: "run" }[call.tool] ?? "other";
    }
    let view = ["view", "edit"].includes(kind) ? viewOf(call, content, kind, root) : null;
    if (view && backgroundOutput(view.file)) { kind = "run"; view = null; }
    let reread = 0;
    if (view?.file && view.lines.length) {
      const shown = seen.get(view.file) ?? new Map();
      const again = [];
      const now = new Map();
      for (const { text } of view.lines) {
        const before = shown.get(text) ?? 0, here = now.get(text) ?? 0;
        if (here < before) again.push(text);
        now.set(text, here + 1);
      }
      for (const [text, times] of now) shown.set(text, Math.max(shown.get(text) ?? 0, times));
      seen.set(view.file, shown);
      reread = again.length ? tokens(again.join("\n")) : 0;
    }
    const numbers = view?.numbered && view.lines.length ? view.lines.map((l) => l.n) : null;
    rows.push({
      seq: event.seq, turn: call.turn, later: turns - call.turn, tool: label, kind,
      file: view?.file ?? null,
      first: numbers ? numbers.reduce((a, b) => Math.min(a, b)) : null,
      last: numbers ? numbers.reduce((a, b) => Math.max(a, b)) : null,
      tokens: tokens(content), reread, status: event.status ?? null,
      command: command ?? (call.input?.file_path ?? call.input?.pattern ?? null),
    });
  }
  // Claude Code reports num_turns per attempt, which is its tool calls plus one; parallel calls
  // count once each there and share one step here. The check is on the calls.
  // An attempt with no end (the run was cut) is left out of both counts.
  let callsInEnded = 0, open = 0, reportedCalls = null;
  for (const event of trajectory.events) {
    if (event.type === "tool_call") open++;
    if (event.type === "attempt_end") { callsInEnded += open; open = 0; reportedCalls = (reportedCalls ?? 0) + event.num_turns - 1; }
  }
  // swelike-py reports its model calls, one per step; Claude Code's count includes other models.
  const reportedSteps = trajectory.participant?.scaffold === "swelike-py" ? trajectory.usage?.model_calls ?? null : null;
  return { rows, turns, calls: calls.size, callsInEnded, reportedCalls, reportedSteps };
}

// ---- Command line ---------------------------------------------------------------------------

export function* runsIn(dir) {
  const text = fs.readFileSync(path.join(dir, "pair.jsonl"), "utf8");
  for (const line of text.split("\n")) if (line) yield JSON.parse(line);
}

export const rootOf = (run) => "/" + run.repo.split("/")[1];

const COLUMNS = ["seq", "turn", "later", "tool", "kind", "file", "first", "last", "tokens", "reread"];

function main() {
  const [dir, flag, id] = process.argv.slice(2);
  if (!dir || !["--run", "--survey"].includes(flag) || (flag === "--run" && !id)) {
    console.error("usage: node tools/studies/reading/events.mjs DIR --run TRAJECTORY_ID | --survey");
    return 2;
  }
  if (flag === "--run") {
    const run = [...runsIn(dir)].find((r) => r.trajectory_id === id);
    if (!run) { console.error(`no run ${id} in ${dir}/pair.jsonl`); return 1; }
    const { rows, turns, calls, reportedCalls, reportedSteps } = eventsOf(run.trajectory, rootOf(run));
    console.log(`${run.trajectory_id}  ${run.agent_config_id}  ${run.instance_id}  resolved=${run.resolved}`);
    console.log(`${turns} steps, ${calls} tool calls${reportedCalls === null ? "" : ` (the agent reports ${reportedCalls})`}${reportedSteps === null ? "" : ` (it reports ${reportedSteps} model calls)`}, ${rows.length} tool results`);
    console.log([...COLUMNS, "command"].join("\t"));
    for (const row of rows) {
      const shown = String(row.command ?? "").replace(/\s+/g, " ").slice(0, 90);
      console.log([...COLUMNS.map((c) => row[c] ?? "-"), shown].join("\t"));
    }
    const total = rows.reduce((s, r) => s + r.tokens, 0);
    const byKind = {};
    for (const r of rows) byKind[r.kind] = (byKind[r.kind] ?? 0) + r.tokens;
    console.log(`tokens ${total}; by kind ${JSON.stringify(byKind)}; reread ${rows.reduce((s, r) => s + r.reread, 0)}`);
    return 0;
  }
  // --survey: how the rules sort every run, per configuration, and which programs fall to `run`.
  const per = new Map();
  for (const run of runsIn(dir)) {
    const { rows, turns, callsInEnded, reportedCalls, reportedSteps } = eventsOf(run.trajectory, rootOf(run));
    const s = per.get(run.agent_config_id) ?? { runs: 0, kinds: {}, programs: {}, mixed: [], turnsOff: [], stepsOff: [], rereads: 0 };
    s.runs++;
    if (reportedCalls !== null && reportedCalls !== callsInEnded) s.turnsOff.push(run.trajectory_id);
    if (reportedSteps !== null && reportedSteps !== turns) s.stepsOff.push(`${run.trajectory_id} (${turns} against ${reportedSteps})`);
    for (const r of rows) {
      s.kinds[r.kind] = (s.kinds[r.kind] ?? 0) + r.tokens;
      s.rereads += r.reread;
      if (r.kind === "run") s.programs[r.tool] = (s.programs[r.tool] ?? 0) + r.tokens;
      if (r.kind === "mixed" && s.mixed.length < 8) s.mixed.push(String(r.command).replace(/\s+/g, " ").slice(0, 100));
    }
    per.set(run.agent_config_id, s);
  }
  for (const [config, s] of per) {
    const total = Object.values(s.kinds).reduce((a, b) => a + b, 0);
    console.log(`${config}: ${s.runs} runs, ${total} tokens read; runs whose tool calls differ from the agent's count: ${s.turnsOff.length} ${s.turnsOff.join(" ")}`);
    for (const [k, v] of Object.entries(s.kinds).sort((a, b) => b[1] - a[1])) console.log(`  ${k.padEnd(7)} ${(100 * v / total).toFixed(1)}%`);
    if (s.stepsOff.length || config.startsWith("swelike")) console.log(`  runs whose steps differ from the model calls it reports: ${s.stepsOff.length} ${s.stepsOff.slice(0, 10).join(" ")}`);
    console.log(`  reread  ${(100 * s.rereads / total).toFixed(1)}% (overlaps the kinds)`);
    console.log(`  largest under run: ${Object.entries(s.programs).sort((a, b) => b[1] - a[1]).slice(0, 15).map(([p, v]) => `${p} ${(100 * v / total).toFixed(1)}%`).join(", ")}`);
    console.log(`  some mixed: ${s.mixed.join("  ||  ")}`);
  }
  return 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) process.exitCode = main();
