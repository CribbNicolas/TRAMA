// The code points Java's String.trim and String.strip remove, compared with Unicode White_Space.
import java.util.*;

public class TrimSet {
    public static void main(String[] args) {
        Set<Integer> ws = new TreeSet<>(List.of(0x20, 0x85, 0xA0, 0x1680, 0x2028, 0x2029, 0x202F, 0x205F, 0x3000));
        for (int c = 0x09; c < 0x0E; c++) ws.add(c);
        for (int c = 0x2000; c < 0x200B; c++) ws.add(c);
        for (String m : new String[]{"trim", "strip"}) {
            Set<Integer> got = new TreeSet<>();
            for (int c = 0; c < 0x110000; c++) {
                if (c >= 0xD800 && c <= 0xDFFF) continue;
                String ch = new String(Character.toChars(c));
                String s = ch + "x" + ch;
                if ((m.equals("trim") ? s.trim() : s.strip()).equals("x")) got.add(c);
            }
            Set<Integer> extra = new TreeSet<>(got); extra.removeAll(ws);
            Set<Integer> missing = new TreeSet<>(ws); missing.removeAll(got);
            System.out.println("java String." + m + "\t" + got.size() + "\textra " + hex(extra) + "\tmissing " + hex(missing));
        }
    }
    static String hex(Set<Integer> s) {
        if (s.isEmpty()) return "-";
        StringBuilder b = new StringBuilder();
        for (int c : s) b.append(b.length() == 0 ? "" : " ").append(String.format("%04X", c));
        return b.toString();
    }
}
