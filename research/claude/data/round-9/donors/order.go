// Round 9, Go: the nearest spelling of J3's adversarial cases that have a run-time answer.
// A failure (TRAMA `fail`) is a panic with a value of type failure; any other panic is printed as "panic".
package main

import (
	"fmt"
	"slices"
)

type failure string

func run(id string, f func() any) {
	r := func() (s string) {
		defer func() {
			if e := recover(); e != nil {
				if v, ok := e.(failure); ok {
					s = "fail " + string(v)
				} else {
					s = "panic"
				}
			}
		}()
		return fmt.Sprintf("%v", f())
	}()
	fmt.Printf("%s\t%s\n", id, r)
}

// catch runs f and turns the failure named into the value given.
func catch(f func() any, name failure, v any) (r any) {
	defer func() {
		if e := recover(); e != nil {
			if e == any(name) {
				r = v
				return
			}
			panic(e)
		}
	}()
	return f()
}

func head(xs []uint64) uint64 {
	if len(xs) == 0 {
		panic(failure("Empty"))
	}
	return xs[0]
}
func fa() uint64   { panic(failure("BadA")) }
func fb() uint64   { panic(failure("BadB")) }
func add(x, y uint64) uint64 { return x + y }
func boom() uint64 { panic(failure("Stop")) }
func inv(x uint64) uint64 {
	if x == 0 {
		panic(failure("Zero"))
	}
	return 100 / x
}
func key(x uint64) uint64 {
	if x == 0 {
		panic(failure("Zero"))
	}
	return x
}

func main() {
	run("A1 xs[0] + head(xs) on [], failure caught", func() any { xs := []uint64{}; return catch(func() any { return xs[0] + head(xs) }, "Empty", 0) })
	run("A2 len(xs) > 0 && xs[0] == 1 on []", func() any { xs := []uint64{}; return len(xs) > 0 && xs[0] == 1 })
	run("A3 add(fa(), fb())", func() any { return add(fa(), fb()) })
	run("A4 out[len(out)] = boom(), Stop caught", func() any {
		return catch(func() any { out := []uint64{}; out[len(out)] = boom(); return out }, "Stop", "[]")
	})
	run("A5 out[i], out[j] = out[j], 7 with i = j = 0", func() any { out, i, j := []uint64{1, 2}, 0, 0; out[i], out[j] = out[j], 7; return out })
	run("B1 for _, x := range out { out = append(out, x) }", func() any {
		out := []uint64{1, 2}
		for _, x := range out {
			out = append(out, x)
		}
		return out
	})
	run("B2 a map that gains keys while ranged: more than one final size among 200 fresh maps", func() any {
		seen := map[int]bool{}
		for t := 0; t < 200; t++ {
			m := map[uint64]uint64{1: 1}
			n := 0
			for k, v := range m {
				m[k+1] = v
				if n++; n > 100 {
					break
				}
			}
			seen[len(m)] = true
		}
		return len(seen) > 1
	})
	run("B3 for i := 0; i < len(rest); i++", func() any {
		rest, total := []uint64{1, 2, 3, 4}, uint64(0)
		for i := 0; i < len(rest); i++ {
			rest = rest[:len(rest)-1]
			if i < len(rest) {
				total += rest[i]
			}
		}
		return total
	})
	run("B3b iterations of the for loop when the body shortens rest", func() any {
		rest, n := []uint64{1, 2, 3, 4}, 0
		for i := 0; i < len(rest); i++ {
			rest = rest[:len(rest)-1]
			n++
		}
		return n
	})
	run("B3b iterations of for i := range len(rest)", func() any {
		rest, n := []uint64{1, 2, 3, 4}, 0
		for range len(rest) {
			rest = rest[:len(rest)-1]
			n++
		}
		return n
	})
	run("G5 map with a loop, then [:1]", func() any {
		return catch(func() any {
			out := []uint64{}
			for _, x := range []uint64{5, 0} {
				out = append(out, inv(x))
			}
			return out[:1]
		}, "Zero", "[]")
	})
	run("G6 slices.SortFunc([0], by key)", func() any {
		return catch(func() any { v := []uint64{0}; slices.SortFunc(v, func(a, b uint64) int { return int(key(a)) - int(key(b)) }); return v }, "Zero", "[]")
	})
	run("G6b key calls when sorting 5 elements", func() any { n := 0; k := func(x uint64) int { n++; return int(x) }; v := []uint64{3, 1, 2, 5, 4}; slices.SortFunc(v, func(a, b uint64) int { return k(a) - k(b) }); return n })
	run("I1 counts[w] += 1 on an absent key", func() any {
		counts := map[string]uint64{}
		for _, w := range []string{"a"} {
			counts[w] += 1
		}
		return counts
	})
	run("I2 map keys after an update: more than one order among 50 fresh maps", func() any {
		seen := map[string]bool{}
		for t := 0; t < 50; t++ {
			m := map[string]int{"a": 1, "b": 2}
			m["a"] = 3
			s := ""
			for k := range m {
				s += k
			}
			seen[s] = true
		}
		return len(seen) > 1
	})
	run("J2 updates before a caught failure", func() any {
		t := []uint64{1}
		r := catch(func() any { t = append(t, 2); if len(t) > 1 { panic(failure("Stop")) }; return 0 }, "Stop", 1).(int)
		return len(t) + r
	})
	run("K1 out = append(out, uint64(len(out))); out = append(out, out...)", func() any {
		out := []uint64{5}
		out = append(out, uint64(len(out)))
		out = append(out, out...)
		return out
	})
}
