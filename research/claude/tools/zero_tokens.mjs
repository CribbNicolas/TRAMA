// Round 2: tokens of the zero-reference samples against R4-J2's TRAMA, Python and Rust.
// Laws and whole-line comments are removed from the samples; R4-J2's files have neither.
// Usage (from the repository root): node research/claude/tools/zero_tokens.mjs
import { getEncoding } from 'js-tiktoken';
import fs from 'fs';

const enc = getEncoding('o200k_base');
const n = s => enc.encode(s).length;
const zero = 'research/claude/data/round-2/zero/';
const j2 = 'docs/review/_records/round-4/work/J2/';
const names = ['top_words', 'key_value', 'merge_intervals', 'rpn', 'group_totals', 'lru', 'ledger', 'tokenizer',
  'histogram', 'matmul', 'sieve', 'lis', 'running_median', 'components', 'k_nearest', 'edit_distance'];
const clean = s => s.split('\n').filter(l => !/^\s*(\/\/|--|law\b)/.test(l)).join('\n');
const tot = { a: 0, b: 0, c: 0, trama: 0, py: 0, rs: 0 };
names.forEach((name, i) => {
  const k = String(i + 1).padStart(2, '0');
  const row = { task: k };
  for (const s of ['a', 'b', 'c']) row[s] = n(clean(fs.readFileSync(`${zero}${s}/t${k}.lang`, 'utf8')));
  row.trama = n(fs.readFileSync(`${j2}trama/t${k}_${name}.trama`, 'utf8'));
  row.py = n(fs.readFileSync(`${j2}py/t${k}_${name}.py`, 'utf8'));
  row.rs = n(fs.readFileSync(`${j2}rs/t${k}_${name}.rs`, 'utf8'));
  for (const key of Object.keys(tot)) tot[key] += row[key];
  console.log(JSON.stringify(row));
});
console.log('TOTAL', JSON.stringify(tot));
