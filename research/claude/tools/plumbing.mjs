// Counts tokens in Rust files that a translator could decide for the author:
// ownership, error plumbing, casts, iterator glue and boilerplate.
// A regex heuristic: each match is tokenized alone, so totals are approximate.
// Usage: node plumbing.mjs <directory of .rs files>
// Needs: npm install --prefix research/claude/tools
import { getEncoding } from 'js-tiktoken';
import fs from 'fs';
import path from 'path';

const enc = getEncoding('o200k_base');
const n = s => enc.encode(s).length;
const cats = {
  ownership: [/&mut\s/g, /&(?=[A-Za-z_\[(\*])/g, /\bmut\s/g, /\.clone\(\)/g, /\.to_string\(\)/g, /\.to_owned\(\)/g, /\.as_str\(\)/g, /\.cloned\(\)/g, /\.copied\(\)/g, /'[a-z]\b(?!')/g, /\b(Box|Rc|RefCell|Cell)</g, /\.borrow(_mut)?\(\)/g, /(?<![\w)\]])\*(?=[a-z_])/g],
  errors: [/\.unwrap\(\)/g, /\.expect\("[^"]*"\)/g, /\?(?=[;.)\s,])/g, /\.map_err\([^)]*\)/g, /\bResult</g, /\bOk\(/g, /\bErr\(/g],
  casts: [/\bas\s+(usize|isize|u8|u16|u32|u64|i8|i16|i32|i64|f32|f64|char)\b/g],
  iterglue: [/\.iter\(\)/g, /\.iter_mut\(\)/g, /\.into_iter\(\)/g, /\.collect(::<[^>]*>+)?\(\)/g, /::<[^>()]*>+/g, /\.chars\(\)/g],
  boiler: [/\bpub\s/g, /^use\s.*$/gm, /#\[derive\([^)]*\)\]/g],
};
const dir = process.argv[2];
const total = { all: 0 };
for (const c of Object.keys(cats)) total[c] = 0;
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.rs')).sort()) {
  const src = fs.readFileSync(path.join(dir, f), 'utf8');
  const row = { all: n(src) };
  for (const [c, res] of Object.entries(cats)) {
    row[c] = 0;
    for (const re of res) for (const m of src.match(re) || []) row[c] += n(m);
  }
  for (const k of Object.keys(row)) total[k] += row[k];
  console.log(f, JSON.stringify(row));
}
const plumbing = Object.keys(cats).reduce((s, c) => s + total[c], 0);
console.log('TOTAL', JSON.stringify(total), `plumbing ${plumbing} = ${(100 * plumbing / total.all).toFixed(1)}%`,
  `without boilerplate ${(100 * (plumbing - total.boiler) / total.all).toFixed(1)}%`);
