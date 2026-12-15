// kernel, scatter and fib in Go: translated (counted lists, checked integers) against direct.
package main

import (
	"fmt"
	"math"
	"math/bits"
	"os"
	"sort"
	"strconv"
	"time"
)

func trPanic(kind, pos string) { panic("T7002 " + kind + " at " + pos) }
func addN(a, b uint64, p string) uint64 {
	s, c := bits.Add64(a, b, 0)
	if c != 0 {
		trPanic("overflow", p)
	}
	return s
}
func subN(a, b uint64, p string) uint64 {
	if b > a {
		trPanic("overflow", p)
	}
	return a - b
}
func addI(a, b int64, p string) int64 {
	s := a + b
	if (s > a) != (b > 0) {
		trPanic("overflow", p)
	}
	return s
}
func mulI(a, b int64, p string) int64 {
	if a == 0 || b == 0 {
		return 0
	}
	c := a * b
	if c/b != a || (a == -1 && b == math.MinInt64) || (b == -1 && a == math.MinInt64) {
		trPanic("overflow", p)
	}
	return c
}
func remI(a, b int64, p string) int64 {
	if b == 0 {
		trPanic("division by zero", p)
	}
	if b == -1 {
		return 0
	}
	return a % b
}

type ListNat struct {
	rc int
	d  []uint64
}
type ListInt struct {
	rc int
	d  []int64
}

func (x *ListNat) unique() *ListNat {
	if x.rc == 1 {
		return x
	}
	x.rc--
	return &ListNat{1, append([]uint64(nil), x.d...)}
}
func (x *ListInt) unique() *ListInt {
	if x.rc == 1 {
		return x
	}
	x.rc--
	return &ListInt{1, append([]int64(nil), x.d...)}
}

const P = "bench 0:0"

//go:noinline
func norm2V1(xs []float32) float32 {
	t1 := make([]float32, len(xs))
	for i, x := range xs {
		t1[i] = x * x
	}
	var s float32
	for _, x := range t1 {
		s += x
	}
	return s
}

//go:noinline
func norm2V2(xs []float32) float32 {
	var s float32
	for _, x := range xs {
		s += float32(x * x) // the conversion forbids fusing the product into the sum (Go spec, floating-point operators)
	}
	return s
}

//go:noinline
func norm2Direct(xs []float32) float32 {
	var s float32
	for _, x := range xs {
		s += x * x
	}
	return s
}

//go:noinline
func norm2Expert(xs []float32) float32 {
	var a0, a1, a2, a3, a4, a5, a6, a7 float32
	i := 0
	for ; i+8 <= len(xs); i += 8 {
		c := xs[i : i+8 : i+8]
		a0 += c[0] * c[0]
		a1 += c[1] * c[1]
		a2 += c[2] * c[2]
		a3 += c[3] * c[3]
		a4 += c[4] * c[4]
		a5 += c[5] * c[5]
		a6 += c[6] * c[6]
		a7 += c[7] * c[7]
	}
	s := a0 + a1 + a2 + a3 + a4 + a5 + a6 + a7
	for ; i < len(xs); i++ {
		s += xs[i] * xs[i]
	}
	return s
}

//go:noinline
func histV1(data []uint8) *ListNat {
	counts := &ListNat{1, make([]uint64, 256)}
	for _, b := range data {
		counts = counts.unique()
		counts.d[b] = addN(counts.d[b], 1, P)
	}
	return counts
}

//go:noinline
func histDirect(data []uint8) []uint64 {
	c := make([]uint64, 256)
	for _, b := range data {
		c[b]++
	}
	return c
}

//go:noinline
func bumpV1(xs *ListInt, i uint64, d int64) *ListInt {
	ys := xs.unique()
	ys.d[i] = addI(ys.d[i], d, P)
	return ys
}

//go:noinline
func scatterV1(n, rounds uint64) int64 {
	acc := &ListInt{1, make([]int64, n)}
	var seed int64 = 12345
	for r := uint64(0); r < rounds; r++ {
		seed = remI(addI(mulI(seed, 1103515245, P), 12345, P), 2147483648, P)
		if seed < 0 {
			trPanic("overflow", P)
		}
		acc = bumpV1(acc, uint64(seed)%n, 1)
		acc = acc.unique()
		acc.d[r%n] = addI(acc.d[r%n], 2, P)
	}
	var s int64
	for _, x := range acc.d {
		s = addI(s, x, P)
	}
	return s
}

//go:noinline
func scatterDirect(n, rounds int) int64 {
	acc := make([]int64, n)
	var seed int64 = 12345
	for r := 0; r < rounds; r++ {
		seed = (seed*1103515245 + 12345) % 2147483648
		acc[int(seed)%n]++
		acc[r%n] += 2
	}
	var s int64
	for _, x := range acc {
		s += x
	}
	return s
}

//go:noinline
func fibV1(n uint64, depth uint32) uint64 {
	if depth > 100000 {
		trPanic("depth limit", P)
	}
	if n < 2 {
		return n
	}
	return addN(fibV1(subN(n, 1, P), depth+1), fibV1(subN(n, 2, P), depth+1), P)
}

//go:noinline
func fibDirect(n uint64) uint64 {
	if n < 2 {
		return n
	}
	return fibDirect(n-1) + fibDirect(n-2)
}

func timed(reps int, f func() string) (float64, string) {
	var ts []float64
	var last string
	for i := 0; i < reps; i++ {
		t := time.Now()
		last = f()
		ts = append(ts, float64(time.Since(t).Nanoseconds())/1e6)
	}
	sort.Float64s(ts)
	return ts[0], last
}

func main() {
	b, v := os.Args[1], os.Args[2]
	size, _ := strconv.Atoi(os.Args[3])
	var ms float64
	var ck string
	switch b {
	case "norm2", "norm2small":
		xs := make([]float32, size)
		for k := range xs {
			if b == "norm2" {
				xs[k] = float32((uint64(k)*2654435761)%2001)/1000.0 - 1.0
			} else {
				xs[k] = float32(k)*0.1 - 37.3
			}
		}
		f := map[string]func([]float32) float32{"v1": norm2V1, "v2": norm2V2, "direct": norm2Direct, "expert": norm2Expert}[v]
		ms, ck = timed(7, func() string { return fmt.Sprintf("%08x", math.Float32bits(f(xs))) })
	case "hist":
		xs := make([]uint8, size)
		for k := range xs {
			xs[k] = uint8((uint64(k) * 2654435761) >> 7)
		}
		sum := func(h []uint64) string {
			var c uint64
			for i, x := range h {
				c += uint64(i+1) * x
			}
			return fmt.Sprint(c)
		}
		if v == "v1" {
			ms, ck = timed(7, func() string { return sum(histV1(xs).d) })
		} else {
			ms, ck = timed(7, func() string { return sum(histDirect(xs)) })
		}
	case "scatter":
		if v == "v1" {
			ms, ck = timed(7, func() string { return fmt.Sprint(scatterV1(100000, uint64(size))) })
		} else {
			ms, ck = timed(7, func() string { return fmt.Sprint(scatterDirect(100000, size)) })
		}
	default:
		if v == "v1" {
			ms, ck = timed(7, func() string { return fmt.Sprint(fibV1(uint64(size), 0)) })
		} else {
			ms, ck = timed(7, func() string { return fmt.Sprint(fibDirect(uint64(size))) })
		}
	}
	fmt.Printf("go %s %s min_ms %.2f check %s\n", b, v, ms, ck)
}
