// Round 9, JavaScript: the nearest spelling of J3's adversarial cases that have a run-time answer.
// A failure (TRAMA `fail`) is an exception class of its own; a panic is any other exception.
"use strict";
class Fail extends Error {}
class Empty extends Fail {}
class BadA extends Fail {}
class BadB extends Fail {}
class Stop extends Fail {}
class Zero extends Fail {}
function run(id, f) {
  let r;
  try { r = JSON.stringify(f()); } catch (e) { r = (e instanceof Fail ? "fail " : "panic ") + e.constructor.name; }
  console.log(id + "\t" + r);
}
const head = (xs) => { if (xs.length === 0) throw new Empty(); return xs[0]; };
run("A1 xs[0] + head(xs) on [], failure caught", () => { try { return [][0] + head([]); } catch (e) { if (e instanceof Empty) return 0; throw e; } });
run("A1 the left operand alone: [][0]", () => String([][0]));
run("A2 xs.length > 0 && xs[0] === 1 on []", () => [].length > 0 && [][0] === 1);
const fa = () => { throw new BadA(); }, fb = () => { throw new BadB(); };
run("A3 add(fa(), fb())", () => ((x, y) => x + y)(fa(), fb()));
const boom = () => { throw new Stop(); };
run("A4 out[out.length] = boom(), Stop caught", () => { const out = []; try { out[out.length] = boom(); return out; } catch (e) { if (e instanceof Stop) return []; throw e; } });
run("A5 [out[i], out[j]] = [out[j], 7] with i = j = 0", () => { const out = [1, 2], i = 0, j = 0; [out[i], out[j]] = [out[j], 7]; return out; });
run("B1 rebinding: out = [...out, x]", () => { let out = [1, 2]; for (const x of out) out = [...out, x]; return out; });
run("B1 in place: out.push(x)", () => { const out = [1, 2]; let n = 0; for (const x of out) { out.push(x); if (++n > 100) return "runs past 100 iterations"; } return out; });
run("B2 a Map that gains keys while iterated", () => { const m = new Map([[1, 1]]); let n = 0; for (const [k, v] of m) { m.set(k + 1, v); if (++n > 100) return "runs past 100 iterations"; } return m.size; });
run("B3 for (let i = 0; i < rest.length; i++)", () => { let rest = [1, 2, 3, 4], total = 0; for (let i = 0; i < rest.length; i++) { rest = rest.slice(0, -1); if (i < rest.length) total += rest[i]; } return total; });
run("B3b iterations of the for loop when the body shortens rest", () => { let rest = [1, 2, 3, 4], n = 0; for (let i = 0; i < rest.length; i++) { rest = rest.slice(0, -1); n++; } return n; });
const inv = (x) => { if (x === 0) throw new Zero(); return Math.trunc(100 / x); };
const caught = (f) => { try { return f(); } catch (e) { if (e instanceof Zero) return []; throw e; } };
run("G5 xs.map(inv).slice(0, 1)", () => caught(() => [5, 0].map(inv).slice(0, 1)));
run("G5 xs.values().map(inv).take(1).toArray()", () => caught(() => [5, 0].values().map(inv).take(1).toArray()));
const key = (x) => { if (x === 0) throw new Zero(); return x; };
run("G6 [0].sort((a, b) => key(a) - key(b))", () => caught(() => [0].sort((a, b) => key(a) - key(b))));
run("G6 [0, 1].sort((a, b) => key(a) - key(b))", () => caught(() => [0, 1].sort((a, b) => key(a) - key(b))));
run("G6b key calls when sorting 5 elements", () => { let n = 0; const k = (x) => (n++, x); [3, 1, 2, 5, 4].sort((a, b) => k(a) - k(b)); return n; });
run("I1 counts[w] += 1 on an absent key (object)", () => { const counts = {}; for (const w of ["a"]) counts[w] += 1; return String(counts.a); });
run("I1 m.set(w, m.get(w) + 1) on an absent key (Map)", () => { const m = new Map(); for (const w of ["a"]) m.set(w, m.get(w) + 1); return String(m.get("a")); });
run("I2 update keeps the place (Map)", () => { const m = new Map([["a", 1], ["b", 2]]); m.set("a", 3); return [...m.keys()]; });
run("I3 Object.keys({a: 1, a: 2}).length", () => Object.keys({ a: 1, a: 2 }).length);
run("J2 updates before a caught failure", () => { let t = [1], r; try { t = [...t, 2]; if (t.length > 1) throw new Stop(); r = 0; } catch (e) { r = 1; } return t.length + r; });
run("K1 out.push(out.length); out.push(...out)", () => { const out = [5]; out.push(out.length); out.push(...out); return out; });
