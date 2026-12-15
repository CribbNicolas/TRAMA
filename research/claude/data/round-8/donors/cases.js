// JavaScript side of round 8: the nearest spelling of each spec/cases row, run.
"use strict";
function show(v) {
  if (typeof v === "string") return JSON.stringify(v);
  if (Array.isArray(v)) return "[" + v.map(show).join(", ") + "]";
  if (Object.is(v, -0)) return "-0";
  return String(v);
}
function run(id, f) {
  let r;
  try { r = show(f()); } catch (e) { r = "raises " + e.constructor.name; }
  console.log(id + "\t" + r);
}
const nan = NaN;
run("div.7/2", () => 7 / 2);
run("div.7%2", () => 7 % 2);
run("div.-7%2", () => -7 % 2);
run("div.min%-1 (BigInt)", () => (-(2n ** 63n)) % -1n);
run("div.5.5%2.0", () => 5.5 % 2.0);
run("flt.1.0/0.0", () => 1.0 / 0.0);
run("flt.[nan]==[nan] (===)", () => [nan] === [nan]);
run("flt.min(nan,1.0)", () => Math.min(nan, 1.0));
run("flt.max(nan,1.0)", () => Math.max(nan, 1.0));
run("flt.min(0.0,-0.0)", () => Math.min(0.0, -0.0));
run("flt.min(-0.0,0.0)", () => Math.min(-0.0, 0.0));
run("flt.len(uniq([0.0,-0.0]))", () => new Set([0.0, -0.0]).size);
run("flt.len(map{0.0,-0.0})", () => new Map([[0.0, 1], [-0.0, 2]]).size);
run("flt.sum([]) reduce", () => [].reduce((a, b) => a + b, 0));
const zero = Number(process.argv.length >= 0) * 0, made = zero / zero;
run("ord.sort([nan,1,-0,0]) numeric", () => [made, 1, -0, 0].sort((x, y) => x - y));
run("ord.sort([1,nan,-0,0]) numeric", () => [1, made, -0, 0].sort((x, y) => x - y));
run("ord.sort([nan,1,-0,0]) default", () => [made, 1, -0, 0].sort());
run("rnd.round(2.5)", () => Math.round(2.5));
run("rnd.round(-2.5)", () => Math.round(-2.5));
run("rnd.round(0.5)", () => Math.round(0.5));
run("rnd.round(-0.5)", () => Math.round(-0.5));
run("rnd.to_int(2.7) trunc", () => Math.trunc(2.7));
run("rnd.to_int(-2.7) trunc", () => Math.trunc(-2.7));
run("rnd.to_float(2^53+1)", () => Number(9007199254740993n));
run("str.to_str(1.0)", () => String(1.0));
run("str.to_str(0.1+0.2)", () => String(0.1 + 0.2));
run("str.to_str(1e21)", () => String(1e21));
run("str.to_str(1e-7)", () => String(1e-7));
run("str.to_str(1e15)", () => String(1e15));
run("str.to_str(1e16)", () => String(1e16));
run("str.to_str(1e-5)", () => String(1e-5));
run("str.to_str(1e-6)", () => String(1e-6));
run("str.to_str(-0.0)", () => String(-0.0));
run("str.to_str(nan)", () => String(nan));
run("str.to_str(inf)", () => String(Infinity));
for (const s of ["1e5", ".5", "5.", "+5", " 5", "1_0.0", "1e999", "inf", "NaN", "Infinity", ""]) {
  run("pf.Number(" + JSON.stringify(s) + ")", () => Number(s));
  run("pf.parseFloat(" + JSON.stringify(s) + ")", () => parseFloat(s));
}
run("txt.len(\u{F1})", () => "\u{F1}".length);
run("txt.len(\u{1F600})", () => "\u{1F600}".length);
run("txt.len(e+acute)", () => "e\u{301}".length);
run("txt.slice(a\u{F1}b,0,2)", () => "a\u{F1}b".slice(0, 2));
run("txt.find(a\u{F1}b,b)", () => "a\u{F1}b".indexOf("b"));
run("txt.slice(abc,2,1) slice", () => "abc".slice(2, 1));
run("txt.slice(abc,2,1) substring", () => "abc".substring(2, 1));
run("txt.slice(abc,1,99) slice", () => "abc".slice(1, 99));
run("trm.trim(nbsp x nbsp)", () => "\u{A0}x\u{A0}".trim());
run("trm.trim(zwsp x)", () => "\u{200B}x\u{200B}".trim());
run("trm.trim(bom x)", () => "\u{FEFF}x\u{FEFF}".trim());
run("trm.trim(tab cr lf x)", () => "\t\r\n x".trim());
run("cas.lower(\u{C0}\u{C9})", () => "\u{C0}\u{C9}".toLowerCase());
run("cas.upper(\u{DF})", () => "\u{DF}".toUpperCase());
run("cas.lower(\u{130})", () => "\u{130}".toLowerCase());
run("cas.lower(\u{38C}\u{3A3}\u{39F}\u{3A3})", () => "\u{38C}\u{3A3}\u{39F}\u{3A3}".toLowerCase());
run("lin.lines(a\\nb\\n) split", () => "a\nb\n".split("\n"));
run("lin.lines() split", () => "".split("\n"));
run("lin.lines(a\\rb) split", () => "a\rb".split("\n"));
run("lin.lines(a\\rb) split regex", () => "a\rb".split(/\r?\n/));
run("lin.lines(a\\r\\nb\\r\\n) split regex", () => "a\r\nb\r\n".split(/\r?\n/));
run("lin.split(a,,b|,)", () => "a,,b".split(","));
run("lin.split(|,)", () => "".split(","));
run("lin.split(a,|,)", () => "a,".split(","));
run("lin.split(abc|)", () => "abc".split(""));
for (const s of ["42", "007", "0", "", "+5", "-0", " 5", "5 ", "1_000", "\u{663}", "5.0", "0x1f", "18446744073709551616"]) {
  run("pn.Number(" + JSON.stringify(s) + ")", () => Number(s));
  run("pn.parseInt(" + JSON.stringify(s) + ",10)", () => parseInt(s, 10));
}
