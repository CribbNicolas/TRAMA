// Round 10, Go: the nearest spelling of prelude entries whose meaning a habit may carry in another way.
package main

import (
	"cmp"
	"fmt"
	"math"
	"slices"
	"sort"
	"strings"
)

func out(id, spelling string, v any) { fmt.Printf("%s\t%s\t%v\n", id, spelling, v) }

func main() {
	xs := []string{"a1", "b1", "a2"}
	k := func(s string) byte { return s[0] }
	orders := map[string]bool{}
	for i := 0; i < 50; i++ {
		m := map[byte][]string{}
		for _, x := range xs {
			m[k(x)] = append(m[k(x)], x)
		}
		var keys []string
		for key := range m {
			keys = append(keys, string(key))
		}
		orders[strings.Join(keys, "")] = true
	}
	out("L1 group_by", "map loop: more than one key order among 50 fresh maps", len(orders) > 1)

	ys := []int{3, 1, 3, 2, 1}
	out("L2 uniq", "slices.Compact", slices.Compact(slices.Clone(ys)))
	s := slices.Clone(ys)
	slices.Sort(s)
	out("L2 uniq", "slices.Sort, then slices.Compact", slices.Compact(s))
	seen := map[int]bool{}
	var kept []int
	for _, x := range ys {
		if !seen[x] {
			seen[x] = true
			kept = append(kept, x)
		}
	}
	out("L2 uniq", "loop with a seen map", kept)

	zs := []string{"ab", "ac", "b"}
	last := map[byte]string{}
	for _, x := range zs {
		last[k(x)] = x
	}
	vals := []string{}
	for _, v := range last {
		vals = append(vals, v)
	}
	slices.Sort(vals)
	out("L3 uniq_by", "map[key] = x, values sorted for printing", vals)

	type p struct {
		n string
		v int
	}
	ps := []p{{"a", 1}, {"b", 2}, {"c", 1}}
	names := func(r []p) []string {
		var o []string
		for _, x := range r {
			o = append(o, x.n)
		}
		return o
	}
	a := slices.Clone(ps)
	slices.SortStableFunc(a, func(x, y p) int { return cmp.Compare(y.v, x.v) })
	out("L4 sort_desc", "slices.SortStableFunc(desc)", names(a))
	b := slices.Clone(ps)
	slices.SortStableFunc(b, func(x, y p) int { return cmp.Compare(x.v, y.v) })
	slices.Reverse(b)
	out("L4 sort_desc", "slices.SortStableFunc(asc), then slices.Reverse", names(b))

	type q struct{ k, i int }
	big := make([]q, 1000)
	for i := range big {
		big[i] = q{i % 2, i}
	}
	stable := func(v []q) bool {
		for i := 1; i < len(v); i++ {
			if v[i].k == v[i-1].k && v[i-1].i > v[i].i {
				return false
			}
		}
		return true
	}
	s1 := slices.Clone(big)
	sort.Slice(s1, func(i, j int) bool { return s1[i].k < s1[j].k })
	out("L5 sort_by stable", "sort.Slice on 1000 pairs", stable(s1))
	s2 := slices.Clone(big)
	slices.SortFunc(s2, func(x, y q) int { return cmp.Compare(x.k, y.k) })
	out("L5 sort_by stable", "slices.SortFunc on 1000 pairs", stable(s2))

	ints := []int64{math.MaxInt64, 1}
	var sum int64
	for _, x := range ints {
		sum += x
	}
	out("L6 sum, Int", "loop with +=", sum)

	for _, c := range [][2]int{{-7, 2}, {7, -2}, {-7, -2}} {
		a, b := c[0], c[1]
		out(fmt.Sprintf("N1 divmod(%d, %d)", a, b), "(a / b, a % b)", fmt.Sprintf("(%d, %d)", a/b, a%b))
	}

	t := []string{string(rune(0x1F600)), string(rune(0xFF61))}
	slices.Sort(t)
	out("T1 sort by code point", "slices.Sort", fmt.Sprintf("[U+%04X U+%04X]", []rune(t[0])[0], []rune(t[1])[0]))
}
