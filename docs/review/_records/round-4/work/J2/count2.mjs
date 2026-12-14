import { readFileSync, readdirSync } from "node:fs";
import { getEncoding } from "js-tiktoken";
const enc = getEncoding("o200k_base"), enc2 = getEncoding("cl100k_base");
const n = (s) => enc.encode(s).length;
let before = 0, after = 0, pyT = 0, rsT = 0, allAfter = 0;
for (const f of readdirSync("trama").sort()) {
  const b = n(readFileSync("trama/" + f, "utf8"));
  let a = b;
  try { a = n(readFileSync("after/" + f, "utf8")); } catch {}
  const py = n(readFileSync("py/" + f.replace(".trama", ".py"), "utf8"));
  const rs = n(readFileSync("rs/" + f.replace(".trama", ".rs"), "utf8"));
  console.log(f.padEnd(28), String(b).padStart(4), String(a).padStart(4), String(py).padStart(4), String(rs).padStart(4));
  before += b; allAfter += a; pyT += py; rsT += rs;
}
console.log("TOTAL before/after/py/rs", before, allAfter, pyT, rsT);
const S = "/home/claude/review/round-4/snapshot/";
for (const f of ["spec/mcp/server-instructions.txt", ".agents/skills/trama-syntax/SKILL.md", "spec/mcp/tools.json"]) {
  const s = readFileSync(S + f, "utf8");
  console.log(f, n(s), enc2.encode(s).length);
}
const forms = [
  "out = push(out, x)", "out.push(x)", "out.append(x)", "out += [x]", "out.push(x);",
  "stack[len(stack) - 1]", "stack[-1]",
  "for i in range(0, n) {", "for i in range(n) {", "for i in 0..n {", "for i in range(n):",
  "match cursor {\n  Some(i) => {\n    out = push(out, xs[i])\n    cursor = prev[i]\n  }\n  None => { break }\n}",
  "while Some(i) = cursor {\n  out.push(xs[i])\n  cursor = prev[i]\n}",
  "min(min(a, b), c)", "min(a, b, c)",
  "sorted = concat(push(take(sorted, pos), x), drop(sorted, pos))", "sorted.insert_at(pos, x)",
  "ledger with (balances: put(ledger.balances, account, deposit))", "ledger.balances[account] = deposit",
  "match get(m, k) {\n  Some(v) => v\n  None => fail Missing(k)\n}", "get(m, k) else fail Missing(k)",
];
for (const s of forms) console.log(String(n(" " + s)).padStart(3), JSON.stringify(s));
// code as JSON tool argument
let jb = 0, jp = 0, jr = 0;
for (const f of readdirSync("trama")) {
  jb += n(JSON.stringify(readFileSync("trama/" + f, "utf8")));
  jp += n(JSON.stringify(readFileSync("py/" + f.replace(".trama", ".py"), "utf8")));
  jr += n(JSON.stringify(readFileSync("rs/" + f.replace(".trama", ".rs"), "utf8")));
}
console.log("as JSON string: trama/py/rs", jb, jp, jr);
