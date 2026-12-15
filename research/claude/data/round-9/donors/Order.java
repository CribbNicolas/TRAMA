// Round 9, Java: the nearest spelling of J3's adversarial cases that have a run-time answer.
// A failure (TRAMA `fail`) is an exception class of its own; any other exception is printed as "panic".
import java.util.*;
import java.util.function.Supplier;
import java.util.stream.Collectors;

public class Order {
    static class Fail extends RuntimeException { Fail(String n) { super(n); } }
    static void run(String id, Supplier<Object> f) {
        String r;
        try { r = String.valueOf(f.get()); }
        catch (Fail e) { r = "fail " + e.getMessage(); }
        catch (Throwable e) { r = "panic " + e.getClass().getSimpleName(); }
        System.out.println(id + "\t" + r);
    }
    static Object caught(Supplier<Object> f, String name, Object v) {
        try { return f.get(); } catch (Fail e) { if (e.getMessage().equals(name)) return v; throw e; }
    }
    static long head(List<Long> xs) { if (xs.isEmpty()) throw new Fail("Empty"); return xs.get(0); }
    static long fa() { throw new Fail("BadA"); }
    static long fb() { throw new Fail("BadB"); }
    static long add(long x, long y) { return x + y; }
    static long boom() { throw new Fail("Stop"); }
    static long inv(long x) { if (x == 0) throw new Fail("Zero"); return 100 / x; }
    static long key(long x) { if (x == 0) throw new Fail("Zero"); return x; }

    public static void main(String[] args) {
        run("A1 xs.get(0) + head(xs) on [], failure caught", () -> caught(() -> { List<Long> xs = List.of(); return xs.get(0) + head(xs); }, "Empty", 0));
        run("A1 array: xs[0] + head on [], failure caught", () -> caught(() -> { long[] xs = {}; return xs[0] + head(List.of()); }, "Empty", 0));
        run("A2 !xs.isEmpty() && xs.get(0) == 1 on []", () -> { List<Long> xs = List.of(); return !xs.isEmpty() && xs.get(0) == 1; });
        run("A3 add(fa(), fb())", () -> add(fa(), fb()));
        run("A4 array: out[out.length] = boom(), Stop caught", () -> caught(() -> { long[] out = {}; out[out.length] = boom(); return Arrays.toString(out); }, "Stop", "[]"));
        run("A4 list: out.set(out.size(), boom()), Stop caught", () -> caught(() -> { List<Long> out = new ArrayList<>(); out.set(out.size(), boom()); return out; }, "Stop", "[]"));
        run("B1 for (long x : out) out.add(x)", () -> { List<Long> out = new ArrayList<>(List.of(1L, 2L)); for (long x : out) out.add(x); return out; });
        run("B2 a LinkedHashMap that gains keys while iterated", () -> { Map<Long, Long> m = new LinkedHashMap<>(Map.of(1L, 1L)); for (var e : m.entrySet()) m.put(e.getKey() + 1, e.getValue()); return m.size(); });
        run("B2 the same, starting from two entries", () -> { Map<Long, Long> m = new LinkedHashMap<>(); m.put(1L, 1L); m.put(10L, 10L); for (var e : m.entrySet()) m.put(e.getKey() + 1, e.getValue()); return m.size(); });
        run("B3 for (int i = 0; i < rest.size(); i++)", () -> { List<Long> rest = new ArrayList<>(List.of(1L, 2L, 3L, 4L)); long total = 0; for (int i = 0; i < rest.size(); i++) { rest.remove(rest.size() - 1); if (i < rest.size()) total += rest.get(i); } return total; });
        run("B3b iterations of the for loop when the body shortens rest", () -> { List<Long> rest = new ArrayList<>(List.of(1L, 2L, 3L, 4L)); int n = 0; for (int i = 0; i < rest.size(); i++) { rest.remove(rest.size() - 1); n++; } return n; });
        run("G5 stream().map(inv).limit(1)", () -> caught(() -> List.of(5L, 0L).stream().map(Order::inv).limit(1).collect(Collectors.toList()), "Zero", "[]"));
        run("G6 sort([0], comparing(key))", () -> caught(() -> { List<Long> v = new ArrayList<>(List.of(0L)); v.sort(Comparator.comparing(Order::key)); return v; }, "Zero", "[]"));
        run("G6b key calls when sorting 5 elements", () -> { int[] n = {0}; List<Long> v = new ArrayList<>(List.of(3L, 1L, 2L, 5L, 4L)); v.sort(Comparator.comparing(x -> { n[0]++; return x; })); return n[0]; });
        run("I1 counts.put(w, counts.get(w) + 1) on an absent key", () -> { Map<String, Long> counts = new HashMap<>(); for (String w : List.of("a")) counts.put(w, counts.get(w) + 1); return counts; });
        run("I2 HashMap keys, b inserted before a, then a updated", () -> { Map<String, Long> m = new HashMap<>(); m.put("b", 2L); m.put("a", 1L); m.put("a", 3L); return m.keySet(); });
        run("I3 Map.of(a, 1, a, 2)", () -> Map.of("a", 1, "a", 2).size());
        run("J2 updates before a caught failure", () -> { List<Long> t = new ArrayList<>(List.of(1L)); int r; try { t.add(2L); if (t.size() > 1) throw new Fail("Stop"); r = 0; } catch (Fail e) { r = 1; } return t.size() + r; });
        run("K1 out.add(out.size()); out.addAll(out)", () -> { List<Long> out = new ArrayList<>(List.of(5L)); out.add((long) out.size()); out.addAll(out); return out; });
    }
}
