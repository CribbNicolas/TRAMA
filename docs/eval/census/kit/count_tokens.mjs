// Usage: NODE_PATH=... node count_tokens.mjs attempts.trama attempts.py attempts.rs  -> tokens.json (stdout: table)
import { createRequire } from 'module'; import fs from 'fs';
const require = createRequire(import.meta.url);
const { getEncoding } = require('js-tiktoken'); const { countTokens } = require('@anthropic-ai/tokenizer');
const o200k = getEncoding('o200k_base'), cl100k = getEncoding('cl100k_base');
const T = { o200k: s => o200k.encode(s).length, cl100k: s => cl100k.encode(s).length, claude_legacy: s => countTokens(s) };
const split = f => { const parts = fs.readFileSync(f, 'utf8').split(/^(?:\/\/|#)== (\w+)\n/m); const o = {}; for (let i = 1; i < parts.length; i += 2) o[parts[i]] = parts[i + 1].trim() + '\n'; return o; };
const langs = { trama: split(process.argv[2]), python: split(process.argv[3]), rust: split(process.argv[4]) };
const out = { per_task: {}, totals: {}, refs: {} };
for (const [l, tasks] of Object.entries(langs)) { out.totals[l] = { o200k: 0, cl100k: 0, claude_legacy: 0 };
  for (const [id, src] of Object.entries(tasks)) { (out.per_task[id] ||= {})[l] = {}; for (const [n, f] of Object.entries(T)) { const c = f(src); out.per_task[id][l][n] = c; out.totals[l][n] += c; } } }
for (const f of process.argv.slice(5)) { const s = fs.readFileSync(f, 'utf8'); out.refs[f.split('/').slice(-2).join('/')] = Object.fromEntries(Object.entries(T).map(([n, g]) => [n, g(s)])); }
fs.writeFileSync('tokens.json', JSON.stringify(out, null, 1));
console.log('task\ttrama\tpython\trust\tT/R\tT/P   (o200k)');
for (const [id, v] of Object.entries(out.per_task)) console.log([id, v.trama.o200k, v.python.o200k, v.rust.o200k, (v.trama.o200k / v.rust.o200k).toFixed(2), (v.trama.o200k / v.python.o200k).toFixed(2)].join('\t'));
console.log(JSON.stringify(out.totals)); console.log(JSON.stringify(out.refs));
