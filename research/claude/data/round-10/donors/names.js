// Round 10, JavaScript: the nearest spelling of prelude entries whose meaning a habit may carry in another way.
"use strict";
const out = (id, spelling, v) => console.log(id + "\t" + spelling + "\t" + JSON.stringify(v));

const xs = ["a1", "b1", "a2"], k = (s) => s[0];
out("L1 group_by", "Object.groupBy", Object.entries(Object.groupBy(xs, k)));
out("L1 group_by", "Map.groupBy", [...Map.groupBy(xs, k)]);

const ys = [3, 1, 3, 2, 1];
out("L2 uniq", "[...new Set(xs)]", [...new Set(ys)]);
out("L2 uniq", "filter((x, i) => xs.indexOf(x) === i)", ys.filter((x, i) => ys.indexOf(x) === i));

const zs = ["ab", "ac", "b"];
out("L3 uniq_by", "new Map(xs.map(x => [key(x), x])).values()", [...new Map(zs.map((x) => [k(x), x])).values()]);
const seen = new Set();
out("L3 uniq_by", "filter with a seen set", zs.filter((x) => (seen.has(k(x)) ? false : (seen.add(k(x)), true))));

const ps = [["a", 1], ["b", 2], ["c", 1]], names = (r) => r.map((p) => p[0]);
out("L4 sort_desc", "sort((x, y) => y[1] - x[1])", names([...ps].sort((x, y) => y[1] - x[1])));
out("L4 sort_desc", "sort((x, y) => x[1] - y[1]).reverse()", names([...ps].sort((x, y) => x[1] - y[1]).reverse()));
out("L4 sort_desc", "toSorted(...).toReversed()", names(ps.toSorted((x, y) => x[1] - y[1]).toReversed()));

const big = Array.from({ length: 1000 }, (_, i) => [i % 2, i]);
const s = [...big].sort((x, y) => x[0] - y[0]);
out("L5 sort_by stable", "sort on 1000 pairs", s.every((p, i) => i === 0 || p[0] !== s[i - 1][0] || s[i - 1][1] < p[1]));

out("L6 sum, Int", "[2 ** 63 - 1, 1].reduce((a, b) => a + b)", String([2 ** 63 - 1, 1].reduce((a, b) => a + b)));
out("L6 sum, Int", "BigInt", String([2n ** 63n - 1n, 1n].reduce((a, b) => a + b)));
out("L6 sum, Int", "2 ** 53 + 1 as a Number", String(2 ** 53 + 1));

for (const [a, b] of [[-7, 2], [7, -2], [-7, -2]]) {
  out(`N1 divmod(${a}, ${b})`, "[Math.trunc(a / b), a % b]", [Math.trunc(a / b), a % b]);
  out(`N1 divmod(${a}, ${b})`, "[Math.floor(a / b), a - b * Math.floor(a / b)]", [Math.floor(a / b), a - b * Math.floor(a / b)]);
}

const t = [String.fromCodePoint(0x1f600), String.fromCodePoint(0xff61)];
const cp = (r) => r.map((c) => "U+" + c.codePointAt(0).toString(16).toUpperCase().padStart(4, "0"));
out("T1 sort by code point", "sort()", cp([...t].sort()));
out("T1 sort by code point", "sort((a, b) => a < b ? -1 : 1)", cp([...t].sort((a, b) => (a < b ? -1 : 1))));
out("T1 sort by code point", "sort(localeCompare)", cp([...t].sort((a, b) => a.localeCompare(b))));
