// Round 10, Java: the nearest spelling of prelude entries whose meaning a habit may carry in another way.
import java.util.*;
import java.util.function.Function;
import java.util.stream.*;

public class Names {
    static void out(String id, String spelling, Object v) { System.out.println(id + "\t" + spelling + "\t" + v); }
    static String tryIt(java.util.concurrent.Callable<Object> f) {
        try { return String.valueOf(f.call()); } catch (Exception e) { return "exception " + e.getClass().getSimpleName(); }
    }
    record P(String n, int v) {}

    public static void main(String[] args) {
        List<String> xs = List.of("a1", "b1", "a2");
        Function<String, Character> k = s -> s.charAt(0);
        out("L1 group_by", "Collectors.groupingBy", xs.stream().collect(Collectors.groupingBy(k)));

        List<Integer> ys = List.of(3, 1, 3, 2, 1);
        out("L2 uniq", "stream().distinct()", ys.stream().distinct().toList());
        out("L2 uniq", "new ArrayList<>(new HashSet<>(xs))", new ArrayList<>(new HashSet<>(ys)));

        List<String> zs = List.of("ab", "ac", "b");
        out("L3 uniq_by", "Collectors.toMap(key, x -> x)", tryIt(() -> zs.stream().collect(Collectors.toMap(k, x -> x)).values()));

        List<P> ps = List.of(new P("a", 1), new P("b", 2), new P("c", 1));
        Function<List<P>, List<String>> names = r -> r.stream().map(P::n).toList();
        List<P> a = new ArrayList<>(ps);
        a.sort(Comparator.comparingInt(P::v).reversed());
        out("L4 sort_desc", "sort(comparing(v).reversed())", names.apply(a));
        List<P> b = new ArrayList<>(ps);
        b.sort(Comparator.comparingInt(P::v));
        Collections.reverse(b);
        out("L4 sort_desc", "sort(comparing(v)), then Collections.reverse", names.apply(b));

        List<int[]> big = new ArrayList<>();
        for (int i = 0; i < 1000; i++) big.add(new int[] {i % 2, i});
        big.sort(Comparator.comparingInt(p -> p[0]));
        boolean st = true;
        for (int i = 1; i < big.size(); i++) if (big.get(i)[0] == big.get(i - 1)[0] && big.get(i - 1)[1] > big.get(i)[1]) st = false;
        out("L5 sort_by stable", "List.sort on 1000 pairs", st);

        long[] ints = {Long.MAX_VALUE, 1};
        out("L6 sum, Int", "LongStream.of(...).sum()", LongStream.of(ints).sum());
        out("L6 sum, Int", "Math.addExact", tryIt(() -> Math.addExact(ints[0], ints[1])));

        int[][] cs = {{-7, 2}, {7, -2}, {-7, -2}};
        for (int[] c : cs) {
            String id = "N1 divmod(" + c[0] + ", " + c[1] + ")";
            out(id, "(a / b, a % b)", "(" + c[0] / c[1] + ", " + c[0] % c[1] + ")");
            out(id, "(Math.floorDiv, Math.floorMod)", "(" + Math.floorDiv(c[0], c[1]) + ", " + Math.floorMod(c[0], c[1]) + ")");
        }

        List<String> t = new ArrayList<>(List.of(new String(Character.toChars(0x1F600)), new String(Character.toChars(0xFF61))));
        Collections.sort(t);
        out("T1 sort by code point", "Collections.sort (String.compareTo)",
            t.stream().map(s -> String.format("U+%04X", s.codePointAt(0))).toList());
    }
}
