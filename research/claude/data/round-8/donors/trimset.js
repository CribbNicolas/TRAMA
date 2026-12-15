// The code points JavaScript's String.prototype.trim removes, compared with Unicode White_Space.
const WS = [9, 10, 11, 12, 13, 0x20, 0x85, 0xA0, 0x1680, ...Array.from({length: 11}, (_, i) => 0x2000 + i), 0x2028, 0x2029, 0x202F, 0x205F, 0x3000];
const got = [];
for (let c = 0; c < 0x110000; c++) {
  if (c >= 0xD800 && c <= 0xDFFF) continue;
  const ch = String.fromCodePoint(c);
  if ((ch + "x" + ch).trim() === "x") got.push(c);
}
const hex = (xs) => xs.length ? xs.map((c) => c.toString(16).toUpperCase().padStart(4, "0")).join(" ") : "-";
console.log("javascript trim\t" + got.length + "\textra " + hex(got.filter((c) => !WS.includes(c))) + "\tmissing " + hex(WS.filter((c) => !got.includes(c))));
