// Sizes of top-level TRAMA definitions in tokens (o200k_base).
// Usage: node defsize.mjs <directory of .trama files>
import { getEncoding } from 'js-tiktoken';
import fs from 'fs';
import path from 'path';

const enc = getEncoding('o200k_base');
const defs = [];
for (const f of fs.readdirSync(process.argv[2]).filter(f => f.endsWith('.trama')).sort()) {
  let cur = null;
  for (const line of fs.readFileSync(path.join(process.argv[2], f), 'utf8').split('\n')) {
    if (/^(fn|law|type|tool)\b/.test(line)) { if (cur) defs.push(cur); cur = { f, head: line.slice(0, 40), text: '' }; }
    if (cur) cur.text += line + '\n';
  }
  if (cur) defs.push(cur);
}
const sized = defs.map(d => ({ ...d, n: enc.encode(d.text).length })).sort((a, b) => a.n - b.n);
const ns = sized.map(d => d.n);
const q = p => ns[Math.floor(p * (ns.length - 1))];
console.log(`definitions ${ns.length}, median ${q(0.5)}, p90 ${q(0.9)}, max ${ns[ns.length - 1]}`);
for (const d of sized.slice(-4)) console.log(d.n, d.f, d.head);
