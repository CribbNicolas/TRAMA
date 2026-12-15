// Go side of round 8: the nearest spelling of each spec/cases row, run.
package main

import (
	"bufio"
	"fmt"
	"math"
	"slices"
	"sort"
	"strconv"
	"strings"
	"unicode/utf8"
)

func run(id string, f func() any) {
	r := func() (s string) {
		defer func() {
			if e := recover(); e != nil {
				s = "panics"
			}
		}()
		return fmt.Sprintf("%#v", f())
	}()
	fmt.Printf("%s\t%s\n", id, r)
}

func scanLines(s string) []string {
	sc := bufio.NewScanner(strings.NewReader(s))
	out := []string{}
	for sc.Scan() {
		out = append(out, sc.Text())
	}
	return out
}

func main() {
	seven, two, minusOne, zero := int64(7), int64(2), int64(-1), 0.0
	minI := int64(math.MinInt64)
	nan := math.NaN()
	run("div.7/2", func() any { return seven / two })
	run("div.-7%2", func() any { return -seven % two })
	run("div.min%-1", func() any { return minI % minusOne })
	run("div.min/-1", func() any { return minI / minusOne })
	run("flt.1.0/0.0 (variables)", func() any { return 1.0 / zero })
	run("flt.min(nan,1.0)", func() any { return math.Min(nan, 1.0) })
	run("flt.max(nan,1.0)", func() any { return math.Max(nan, 1.0) })
	run("flt.min(0.0,-0.0)", func() any { return strconv.FormatFloat(math.Min(0.0, math.Copysign(0, -1)), 'g', -1, 64) })
	run("flt.min(-0.0,0.0)", func() any { return strconv.FormatFloat(math.Min(math.Copysign(0, -1), 0.0), 'g', -1, 64) })
	run("flt.len(uniq([0.0,-0.0])) map", func() any { m := map[float64]int{0.0: 1}; m[math.Copysign(0, -1)] = 2; return len(m) })
	made := zero / zero
	run("ord.0.0/0.0 signbit", func() any { return math.Signbit(made) })
	run("ord.sort.Float64s([nan,1.0,-0.0,0.0])", func() any { v := []float64{made, 1.0, math.Copysign(0, -1), 0.0}; sort.Float64s(v); return fmt.Sprint(v) })
	run("ord.slices.Max([nan,1.0])", func() any { return slices.Max([]float64{made, 1.0}) })
	run("rnd.round(2.5)", func() any { return math.Round(2.5) })
	run("rnd.round(-2.5)", func() any { return math.Round(-2.5) })
	run("rnd.round(0.5)", func() any { return math.Round(0.5) })
	big, inf := 1e30, math.Inf(1)
	run("rnd.int64(round(1e30))", func() any { return int64(math.Round(big)) })
	run("rnd.int64(round(nan))", func() any { return int64(math.Round(nan)) })
	run("rnd.int64(round(inf))", func() any { return int64(math.Round(inf)) })
	run("rnd.int64(2.7)", func() any { f := 2.7; return int64(f) })
	run("rnd.uint8(300)", func() any { v := 300; return uint8(v) })
	pointOne, pointTwo := 0.1, 0.2
	for i, v := range []float64{1.0, pointOne + pointTwo, 1e21, 1e-7, 1e20, 1e-5, 1e-4, math.Copysign(0, -1), nan, inf} {
		v := v
		label := []string{"1.0", "0.1+0.2", "1e21", "1e-7", "1e20", "1e-5", "1e-4", "-0.0", "nan", "inf"}[i]
		run("str.Sprint("+label+")", func() any { return fmt.Sprint(v) })
	}
	for _, s := range []string{"1e5", ".5", "5.", "+5", " 5", "1_0.0", "1e999", "inf", "NaN", "infinity"} {
		s := s
		run(fmt.Sprintf("pf.ParseFloat(%q)", s), func() any { v, err := strconv.ParseFloat(s, 64); if err != nil { return "err" }; return v })
	}
	run("txt.len(\u00F1)", func() any { return len("\u00F1") })
	run("txt.len(\U0001F600)", func() any { return len("\U0001F600") })
	run("txt.RuneCount(e+acute)", func() any { return utf8.RuneCountInString("e\u0301") })
	run("txt.slice(a\u00F1b,0,2)", func() any { s, j := "a\u00F1b", 2; return s[0:j] })
	run("txt.slice(abc,2,1)", func() any { s, i, j := "abc", 2, 1; return s[i:j] })
	run("txt.slice(abc,1,99)", func() any { s, j := "abc", 99; return s[1:j] })
	run("trm.TrimSpace(nbsp x nbsp)", func() any { return strings.TrimSpace("\u00A0x\u00A0") })
	run("trm.TrimSpace(bom x)", func() any { return strings.TrimSpace("\uFEFFx\uFEFF") })
	run("cas.ToUpper(\u00DF)", func() any { return strings.ToUpper("\u00DF") })
	run("cas.ToLower(\u0130)", func() any { return strings.ToLower("\u0130") })
	run("cas.ToLower(\u038C\u03A3\u039F\u03A3)", func() any { return strings.ToLower("\u038C\u03A3\u039F\u03A3") })
	for _, s := range []string{"a\nb\n", "", "a\r\nb\r\n", "a\rb", "a\u2028b"} {
		s := s
		run(fmt.Sprintf("lin.Split(%q,\\n)", s), func() any { return strings.Split(s, "\n") })
		run(fmt.Sprintf("lin.Scanner(%q)", s), func() any { return scanLines(s) })
	}
	run("lin.split(abc|)", func() any { return strings.Split("abc", "") })
	run("lin.split(|,)", func() any { return strings.Split("", ",") })
	run("lin.split(a,|,)", func() any { return strings.Split("a,", ",") })
	for _, s := range []string{"42", "007", "", "+5", "-0", " 5", "5 ", "1_000", "\u0663", "5.0", "0x1f", "18446744073709551616"} {
		s := s
		run(fmt.Sprintf("pn.ParseUint(%q,10)", s), func() any { v, err := strconv.ParseUint(s, 10, 64); if err != nil { return "err" }; return v })
		run(fmt.Sprintf("pn.Atoi(%q)", s), func() any { v, err := strconv.Atoi(s); if err != nil { return "err" }; return v })
	}
}
