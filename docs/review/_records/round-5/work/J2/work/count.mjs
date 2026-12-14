import fs from 'node:fs'; import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire('/tmp/trama-measure/node_modules/');
const { getEncoding } = require('js-tiktoken');
const { countTokens } = require('@anthropic-ai/tokenizer');
const o200k = getEncoding('o200k_base'), cl100k = getEncoding('cl100k_base');
const root = process.argv[2];
const langs = [['trama','trama'],['trama19','txt'],['swift','swift'],['rust','rs'],['mojo','mojo'],['roc','roc']];
const rows = {};
for (const [lang, ext] of langs) for (let p = 1; p <= 6; p++) {
  const dir = lang === 'rust' ? path.join(root, 'rust/src') : path.join(root, lang);
  const f = path.join(dir, `p${p}.${ext}`);
  if (!fs.existsSync(f)) continue;
  const s = fs.readFileSync(f, 'utf8').trim() + '\n';
  (rows[lang] ??= {})[p] = [o200k.encode(s).length, cl100k.encode(s).length, countTokens(s), s.split('\n').length - 1];
}
for (const k of [0, 1, 2]) {
  console.log(['o200k_base', 'cl100k_base', 'anthropic-legacy'][k]);
  for (const lang of Object.keys(rows)) {
    const r = rows[lang]; const cells = [1,2,3,4,5,6].map(p => r[p] ? String(r[p][k]).padStart(4) : '   -');
    const tot = Object.values(r).reduce((a, v) => a + v[k], 0);
    console.log(lang.padEnd(8), cells.join(' '), ' total', tot);
  }
}
