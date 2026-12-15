// Token estimates for the texts a model loads (TRAMA-03 section 2).
//
// Usage:  (cd tools && npm ci) && node tools/count_tokens.mjs
//         npm ci installs the tokenizers at the versions pinned in tools/package-lock.json.
//
// The counts use the `o200k_base` encoding, which js-tiktoken bundles. They are estimates:
// other tokenizers, Claude's included, give other numbers. Quote a count with its
// encoding and its date.
import { getEncoding } from "js-tiktoken";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const read = (file) => fs.readFileSync(path.join(root, file), "utf8");
const encoding = getEncoding("o200k_base");
const count = (text) => encoding.encode(text).length;

const tools = JSON.parse(read("spec/mcp/tools.json")).tools;
const instructions = read("spec/mcp/server-instructions.txt");
const skill = read(".agents/skills/trama-syntax/SKILL.md");

console.log(`tool definitions   ${count(JSON.stringify(tools))} tokens`);
for (const tool of tools) console.log(`  ${tool.name.padEnd(14)} ${count(JSON.stringify(tool))}`);
console.log(`server instructions ${count(instructions)} tokens, ${instructions.length} characters`);
console.log(`syntax skill        ${count(skill)} tokens`);
