// Round 12: tokens of a card against the definition it stands for (o200k_base).
// Usage: node r12_cards.mjs trama_defs.jsonl py_defs.jsonl OUT_DIR
// Writes OUT_DIR/trama.tsv (one row per TRAMA function with laws), OUT_DIR/summary.tsv.
import { Tiktoken } from "js-tiktoken/lite";
import o200k from "js-tiktoken/ranks/o200k_base";
import fs from "fs";
const enc = new Tiktoken(o200k);
const tok = (s) => (s ? enc.encode(s).length : 0);
const [tfile, pfile, out] = process.argv.slice(2);
const rows = (f) => fs.readFileSync(f, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l));
const join = (...xs) => xs.filter(Boolean).join("\n");
const summary = [["corpus", "measure", "value"]];
const put = (c, m, v) => summary.push([c, m, String(v)]);
const pct = (a, b) => (b ? ((100 * a) / b).toFixed(1) + "%" : "n/a");
const pct2 = (a, b) => ((100 * a) / b).toFixed(2) + "%";
const median = (xs) => { const s = [...xs].sort((a, b) => a - b); return s.length ? s[Math.floor((s.length - 1) / 2)] : 0; };

// TRAMA: the card variants of the review (R5-DA) and of ADR-0010, against the definition.
const T = rows(tfile);
const tsv = [["file", "name", "laws", "doc", "header", "body", "definition", "card_floor", "card_law_names",
  "card_laws_verbatim", "card_names_and_example", "verbatim_over_definition"]];
for (const r of T) {
  const def = join(r.doc, r.header + " =" + (r.body.startsWith("\n") ? "" : " ") + r.body);
  const floor = join(r.doc, r.header);
  const names = join(floor, ...r.laws.map((l) => "law " + l.name.split(".").pop()));
  const verbatim = join(floor, ...r.laws.map((l) => l.text));
  const ex = r.laws.filter((l) => l.example).sort((a, b) => tok(a.text) - tok(b.text))[0];
  const withEx = join(names, ex ? ex.text : "");
  const n = { def: tok(def), floor: tok(floor), names: tok(names), verbatim: tok(verbatim), withEx: tok(withEx) };
  r.n = n;
  if (r.laws.length)
    tsv.push([r.file, r.name, r.laws.length, tok(r.doc), tok(r.header), tok(r.body), n.def, n.floor, n.names,
      n.verbatim, n.withEx, (n.verbatim / n.def).toFixed(2)]);
}
fs.writeFileSync(`${out}/trama.tsv`, tsv.map((r) => r.join("\t")).join("\n") + "\n");
for (const [label, keep] of [["TRAMA, every function", () => true], ["TRAMA, functions with laws", (r) => r.laws.length],
  ["TRAMA, spec/examples functions with laws", (r) => r.laws.length && r.group === "spec/examples"]]) {
  const S = T.filter(keep);
  const tot = S.reduce((a, r) => a + r.n.def, 0);
  put(label, "functions", S.length);
  put(label, "median definition tokens", median(S.map((r) => r.n.def)));
  put(label, "definitions of 80 tokens or fewer", pct(S.filter((r) => r.n.def <= 80).length, S.length));
  put(label, "their share of all definition tokens", pct(S.filter((r) => r.n.def <= 80).reduce((a, r) => a + r.n.def, 0), tot));
  put(label, "saved by doc and header in place of the definition", pct(tot - S.reduce((a, r) => a + r.n.floor, 0), tot));
  if (label.endsWith("with laws")) {
    for (const [k, name] of [["names", "law names"], ["verbatim", "laws verbatim"], ["withEx", "law names and example"]]) {
      put(label, `card with ${name}: no smaller than the definition`, pct(S.filter((r) => r.n[k] >= r.n.def).length, S.length));
      put(label, `card with ${name}: saved against the definition`, pct(tot - S.reduce((a, r) => a + r.n[k], 0), tot));
      put(label, `card with ${name}, or the definition when smaller: saved`, pct(tot - S.reduce((a, r) => a + Math.min(r.n[k], r.n.def), 0), tot));
    }
  }
}

// Python standard library: doc and header against the whole definition, dedented.
const dedent = (s, ind) => s.split("\n").map((l) => (l.startsWith(ind) ? l.slice(ind.length) : l.trimStart())).join("\n");
const P = rows(pfile).map((r) => {
  const ind = r.full.match(/^\s*/)[0];
  const full = tok(dedent(r.full, ind)), header = tok(dedent(r.header, ind)), doc = tok(dedent(r.doc, ind));
  const card = header + doc, line = header + (r.docline ? tok(r.docline) + 1 : 0);
  return { full, header, doc, card, line };
});
const tot = P.reduce((a, r) => a + r.full, 0);
const L = "Python 3.13 standard library";
put(L, "functions", P.length);
put(L, "median definition tokens", median(P.map((r) => r.full)));
put(L, "definitions of 80 tokens or fewer", pct(P.filter((r) => r.full <= 80).length, P.length));
put(L, "their share of all definition tokens", pct(P.filter((r) => r.full <= 80).reduce((a, r) => a + r.full, 0), tot));
put(L, "with a docstring", pct(P.filter((r) => r.doc).length, P.length));
put(L, "header and whole docstring no smaller than 80% of the definition", pct(P.filter((r) => r.card >= 0.8 * r.full).length, P.length));
put(L, "saved by header and whole docstring in place of the definition", pct(tot - P.reduce((a, r) => a + r.card, 0), tot));
put(L, "saved by header and first docstring line", pct2(tot - P.reduce((a, r) => a + r.line, 0), tot));
put(L, "saved by header and first docstring line, or the definition when smaller", pct2(tot - P.reduce((a, r) => a + Math.min(r.line, r.full), 0), tot));
for (const cap of [80, 200, 500]) {
  const big = P.filter((r) => r.full > cap);
  put(L, `definitions above ${cap} tokens`, pct(big.length, P.length));
  put(L, `their share of all definition tokens (above ${cap})`, pct(big.reduce((a, r) => a + r.full, 0), tot));
}
fs.writeFileSync(`${out}/summary.tsv`, summary.map((r) => r.join("\t")).join("\n") + "\n");
console.log(summary.map((r) => r.join("\t")).join("\n"));
