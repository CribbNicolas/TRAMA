// Java side of round 8: the nearest spelling of each spec/cases row, run.
import java.util.*;
import java.util.function.Supplier;
import java.util.stream.Collectors;

public class Cases {
    static String show(Object v) {
        if (v instanceof String s) { StringBuilder sb = new StringBuilder("\""); s.codePoints().forEach(c -> { if (c == 13) sb.append("\\r"); else if (c == 10) sb.append("\\n"); else if (c < 128) sb.appendCodePoint(c); else sb.append(String.format("\\u{%X}", c)); }); return sb.append("\"").toString(); }
        if (v instanceof List<?> l) return l.stream().map(Cases::show).collect(Collectors.joining(", ", "[", "]"));
        if (v instanceof String[] a) return show(Arrays.asList(a));
        return String.valueOf(v);
    }
    static void run(String id, Supplier<Object> f) {
        String r;
        try { r = show(f.get()); } catch (Throwable e) { r = "throws " + e.getClass().getSimpleName(); }
        System.out.println(id + "\t" + r);
    }
    public static void main(String[] args) {
        long seven = 7, two = 2, minusOne = -1, min = Long.MIN_VALUE;
        double zero = 0.0, nan = Double.NaN;
        run("div.7/2", () -> seven / two);
        run("div.-7%2", () -> -seven % two);
        run("div.min%-1", () -> min % minusOne);
        run("div.min/-1", () -> min / minusOne);
        run("div.floorMod(-7,2)", () -> Math.floorMod(-seven, two));
        run("flt.1.0/0.0", () -> 1.0 / zero);
        run("flt.List.of(nan).equals(List.of(nan))", () -> List.of(nan).equals(List.of(nan)));
        run("flt.min(nan,1.0)", () -> Math.min(nan, 1.0));
        run("flt.min(0.0,-0.0)", () -> Math.min(0.0, -0.0));
        run("flt.min(-0.0,0.0)", () -> Math.min(-0.0, 0.0));
        run("flt.len(uniq([0.0,-0.0])) HashSet<Double>", () -> new HashSet<>(List.of(0.0, -0.0)).size());
        double made = zero / zero;
        run("ord.0.0/0.0 raw sign bit", () -> Double.doubleToRawLongBits(made) < 0);
        run("ord.Arrays.sort([nan,1.0,-0.0,0.0])", () -> { double[] v = {made, 1.0, -0.0, 0.0}; Arrays.sort(v); return Arrays.toString(v); });
        run("ord.Collections.max([nan,1.0])", () -> Collections.max(List.of(made, 1.0)));
        run("flt.Double.equals(0.0,-0.0)", () -> Double.valueOf(0.0).equals(-0.0));
        run("rnd.round(2.5)", () -> Math.round(2.5));
        run("rnd.round(-2.5)", () -> Math.round(-2.5));
        run("rnd.round(0.5)", () -> Math.round(0.5));
        run("rnd.rint(2.5)", () -> Math.rint(2.5));
        run("rnd.round(1e30)", () -> Math.round(1e30));
        run("rnd.round(nan)", () -> Math.round(nan));
        run("rnd.(long)2.7", () -> (long) 2.7);
        run("rnd.(byte)300 as unsigned", () -> Byte.toUnsignedInt((byte) 300));
        double pointOne = 0.1, pointTwo = 0.2;
        double[] vs = {1.0, pointOne + pointTwo, 1e21, 1e-7, 1e6, 1e7, 1e-3, 1e-4, -0.0, nan, Double.POSITIVE_INFINITY};
        String[] ls = {"1.0", "0.1+0.2", "1e21", "1e-7", "1e6", "1e7", "1e-3", "1e-4", "-0.0", "nan", "inf"};
        for (int i = 0; i < vs.length; i++) { double v = vs[i]; run("str.toString(" + ls[i] + ")", () -> Double.toString(v)); }
        for (String s : new String[]{"1e5", ".5", "5.", "+5", " 5", "1_0.0", "1e999", "inf", "NaN", "Infinity", "5d"}) {
            run("pf.parseDouble(\"" + s + "\")", () -> Double.parseDouble(s));
        }
        run("txt.length(\u00f1)", () -> "\u00f1".length());
        run("txt.length(\uD83D\uDE00)", () -> "\uD83D\uDE00".length());
        run("txt.length(e+acute)", () -> "e\u0301".length());
        run("txt.substring(abc,2,1)", () -> "abc".substring(2, 1));
        run("txt.substring(abc,1,99)", () -> "abc".substring(1, 99));
        run("trm.trim(nbsp x nbsp)", () -> "\u00a0x\u00a0".trim());
        run("trm.strip(nbsp x nbsp)", () -> "\u00a0x\u00a0".strip());
        run("trm.strip(bom x)", () -> "\ufeffx\ufeff".strip());
        run("cas.toUpperCase(\u00df) ROOT", () -> "\u00df".toUpperCase(Locale.ROOT));
        run("cas.toLowerCase(\u0130) ROOT", () -> "\u0130".toLowerCase(Locale.ROOT));
        run("cas.toLowerCase(\u038c\u03a3\u039f\u03a3) ROOT", () -> "\u038c\u03a3\u039f\u03a3".toLowerCase(Locale.ROOT));
        for (String s : new String[]{"a\nb\n", "", "a\r\nb\r\n", "a\rb", "a\u2028b", "a\u0085b"}) {
            String lab = s.replace("\r", "\\r").replace("\n", "\\n").replace("\u2028", "U+2028").replace("\u0085", "U+0085");
            run("lin.lines(\"" + lab + "\")", () -> s.lines().collect(Collectors.toList()));
            run("lin.split(\"" + lab + "\",\\n)", () -> s.split("\n"));
        }
        run("lin.split(abc|)", () -> "abc".split(""));
        run("lin.split(|,)", () -> "".split(","));
        run("lin.split(a,,b|,)", () -> "a,,b".split(","));
        run("lin.split(a,|,)", () -> "a,".split(","));
        for (String s : new String[]{"42", "007", "", "+5", "-0", " 5", "5 ", "1_000", "\u0663", "5.0", "0x1f", "18446744073709551615", "18446744073709551616"}) {
            run("pn.parseUnsignedLong(\"" + s + "\")", () -> Long.parseUnsignedLong(s));
            run("pn.parseLong(\"" + s + "\")", () -> Long.parseLong(s));
        }
    }
}
