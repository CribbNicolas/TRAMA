import { getEncoding } from "js-tiktoken";
import { countTokens } from "@anthropic-ai/tokenizer";
import fs from "node:fs";
const o = getEncoding("o200k_base"); const c = (t)=>o.encode(t).length;
const both = (label, t) => console.log(label.padEnd(46), String(c(t)).padStart(6), String(countTokens(t)).padStart(6), (countTokens(t)/c(t)).toFixed(2), `${t.length} chars`);
const tools = JSON.parse(fs.readFileSync("spec/mcp/tools.json","utf8")).tools;
const instr = fs.readFileSync("spec/mcp/server-instructions.txt","utf8");
const skill = fs.readFileSync(".agents/skills/trama-syntax/SKILL.md","utf8");
console.log("piece".padEnd(46), " o200k legacy ratio");
both("tools JSON.stringify compact", JSON.stringify(tools));
both("tools JSON indented(2)", JSON.stringify(tools,null,2));
both("tools: descriptions only", tools.map(t=>t.description).join("\n"));
both("tools: schemas only (compact)", tools.map(t=>JSON.stringify(t.inputSchema)).join("\n"));
both("tools minus $schema/annotations/title", JSON.stringify(tools.map(({name,description,inputSchema})=>{const {$schema,...s}=inputSchema;return {name,description,input_schema:s}})));
both("trama_run only (stage 1a)", JSON.stringify(tools[3]));
both("server instructions", instr);
both("skill (with frontmatter)", skill);
both("skill body (no frontmatter)", skill.replace(/^---[\s\S]*?---\n/,""));
const prel = skill.slice(skill.indexOf("## Prelude"), skill.indexOf("## Reading diagnostics"));
both("prelude section", prel);
const ex = instr.slice(instr.indexOf("The syntax in one example"), instr.indexOf("Rules that differ"));
both("instructions: example block", ex);
both("instructions: 11 rules", instr.slice(instr.indexOf("Rules that differ"), instr.indexOf("The full reference")));
// canonical vs short over spec samples
const S="docs/research/data/tokens/samples/";
let sh=0, ca=0, shl=0, cal=0;
for (const d of ["math4","calc","fizzbuzz","factorial","top-customers","parse-config"]) { const a=fs.readFileSync(S+d+"/trama.trama","utf8").trimEnd(), b=fs.readFileSync(S+d+"/trama.canonical.trama","utf8").trimEnd(); sh+=c(a); ca+=c(b); shl+=countTokens(a); cal+=countTokens(b); console.log(d, c(a), c(b), `+${c(b)-c(a)}`, "| py", fs.existsSync(S+d+"/python.py")?c(fs.readFileSync(S+d+"/python.py","utf8").trimEnd()):"-", "legacy", countTokens(a), fs.existsSync(S+d+"/python.py")?countTokens(fs.readFileSync(S+d+"/python.py","utf8").trimEnd()):"-"); }
console.log("six samples short/canonical o200k", sh, ca, ((ca/sh-1)*100).toFixed(1)+"%", "legacy", shl, cal);
// signature echo lines
both("put echo: saved line", "saved shop.top : ([Order], Nat) -> [(CustomerId, Money)]  pure  @b770  (was @a3f9)\nlaws 2 ran, 2 cached\nall laws pass");
both("find result 2 lines", "shop.top : ([Order], Nat) -> [(CustomerId, Money)]  pure  laws 4/4  @a3f9\n  The `n` customers who paid the most, highest first.\ngroup_by : ([a], (a) -> k) -> Map[k, [a]] where k: Hash  pure  @0c41\n2 of 2");
both("one curated tool signature", "github.issues : (Str, IssueState) -> [Issue] ! {github.read, fail ToolError}  @7c1e");
// python with type hints for top-customers (typed control)
const pyTyped = `from collections import defaultdict


def top(orders: list[Order], n: int) -> list[tuple[str, Decimal]]:
    totals: dict[str, Decimal] = defaultdict(Decimal)
    for order in orders:
        if order.status == Status.PAID:
            totals[order.customer] += order.total
    return sorted(totals.items(), key=lambda item: item[1], reverse=True)[:n]`;
both("top-customers Python WITH type hints", pyTyped);
both("top-customers TRAMA short", fs.readFileSync(S+"top-customers/trama.trama","utf8").trimEnd());
