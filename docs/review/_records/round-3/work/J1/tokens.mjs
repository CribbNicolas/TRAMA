// Token counts (o200k_base, js-tiktoken) for the spellings each surface needs. Estimates.
import { getEncoding } from "js-tiktoken";
import fs from "node:fs";
const enc = getEncoding("o200k_base");
const n = (s) => enc.encode(s).length;
const j = (s) => enc.encode(JSON.stringify(s)).length;
const rows = [
  ["effect row, derived", " ! {fail ConfigError}", "\n# ! {fail ConfigError}", "  (comment line)"],
  ["effect row, in the type", "-> Map[Str, Str] ! {fail ConfigError}", "-> Annotated[dict[str, str], Fails[ConfigError]]", ""],
  ["effect row, decorator", " ! {github.read, slack.write, fail ToolError}", "@effects(\"github.read\", \"slack.write\", fail=ToolError)\n", ""],
  ["bound on effects", " ! only {}", "@pure\n", ""],
  ["try mark", "config = try parse(text)", "config = parse(text)  # try", ""],
  ["law", "law shop.top_is_bounded(orders: [Order], n: Nat) = len(top(orders, n)) <= n", "@law\ndef top_is_bounded(orders: list[Order], n: Nat):\n    return len(top(orders, n)) <= n", ""],
  ["law with implies", "law settings.port_has_a_default(config: Map[Str, Str]) =\n  !has(config, \"port\") implies port(config) == 8080", "@law\ndef port_has_a_default(config: dict[str, str]):\n    return implies(not has(config, \"port\"), lambda: port(config) == 8080)", ""],
  ["distinct", "type shop.CustomerId = distinct Str", "CustomerId = NewType(\"CustomerId\", str)", ""],
  ["sum type", "type shop.Status = Pending | Paid | Refunded(reason: Str)", "class Pending: pass\nclass Paid: pass\n@dataclass(frozen=True)\nclass Refunded:\n    reason: str\ntype Status = Pending | Paid | Refunded", ""],
  ["record", "type shop.Order(id: Nat, customer: CustomerId, total: Money, status: Status)", "@dataclass(frozen=True)\nclass Order:\n    id: Nat\n    customer: CustomerId\n    total: Money\n    status: Status", ""],
  ["failure types", "type settings.ConfigError = MissingEquals(line: Nat) | EmptyKey(line: Nat)", "@dataclass(frozen=True)\nclass MissingEquals:\n    line: Nat\n@dataclass(frozen=True)\nclass EmptyKey:\n    line: Nat\ntype ConfigError = MissingEquals | EmptyKey", ""],
  ["catch one case", "parse_nat(text) catch { _ => 8080 }", "try:\n    port = parse_nat(text)\nexcept Exception:\n    port = 8080", ""],
  ["duration", "now() - 30d", "now() - days(30)", ""],
];
console.log("spelling".padEnd(26), "B".padStart(4), "A".padStart(4));
for (const [name, b, a] of rows) console.log(name.padEnd(26), String(n(b)).padStart(4), String(n(a)).padStart(4));
const dir = "programs";
let tb = 0, ta = 0, jb = 0, ja = 0;
console.log("\nprogram".padEnd(20), "B", "A", "B(json)", "A(json)");
for (const f of fs.readdirSync(dir).filter((x) => /^\d\d_.*\.trama$/.test(x)).sort()) {
  const b = fs.readFileSync(`${dir}/${f}`, "utf8").trim(), a = fs.readFileSync(`${dir}/${f.replace(".trama", ".py")}`, "utf8").trim();
  tb += n(b); ta += n(a); jb += j(b); ja += j(a);
  console.log(f.replace(".trama", "").padEnd(20), n(b), n(a), j(b), j(a));
}
console.log("total".padEnd(20), tb, ta, jb, ja, `A/B plain ${(ta / tb).toFixed(2)} json ${(ja / jb).toFixed(2)}`);
const scripts = ["01_triage", "02_skill_script", "10_busy", "11_labels"];
let sb = 0, sa = 0;
for (const s of scripts) { sb += j(fs.readFileSync(`${dir}/${s}.trama`, "utf8").trim()); sa += j(fs.readFileSync(`${dir}/${s}.py`, "utf8").trim()); }
console.log("scripts only (json)", sb, sa, (sa / sb).toFixed(2));
