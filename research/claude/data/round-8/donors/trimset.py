# The code points Python's str.strip() removes, compared with Unicode White_Space (PropList, 25 code points).
WS = [*range(0x09, 0x0E), 0x20, 0x85, 0xA0, 0x1680, *range(0x2000, 0x200B), 0x2028, 0x2029, 0x202F, 0x205F, 0x3000]
got = [c for c in range(0x110000) if not 0xD800 <= c <= 0xDFFF and (chr(c) + "x" + chr(c)).strip() == "x"]
print("python str.strip\t%d\textra %s\tmissing %s" % (len(got), " ".join("%04X" % c for c in sorted(set(got) - set(WS))) or "-", " ".join("%04X" % c for c in sorted(set(WS) - set(got))) or "-"))
