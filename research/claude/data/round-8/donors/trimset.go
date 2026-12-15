// The code points Go's strings.TrimSpace removes, compared with Unicode White_Space.
package main

import (
	"fmt"
	"strings"
)

func main() {
	ws := map[rune]bool{0x20: true, 0x85: true, 0xA0: true, 0x1680: true, 0x2028: true, 0x2029: true, 0x202F: true, 0x205F: true, 0x3000: true}
	for c := rune(0x09); c < 0x0E; c++ {
		ws[c] = true
	}
	for c := rune(0x2000); c < 0x200B; c++ {
		ws[c] = true
	}
	n, extra, missing := 0, "", ""
	got := map[rune]bool{}
	for c := rune(0); c < 0x110000; c++ {
		if c >= 0xD800 && c <= 0xDFFF {
			continue
		}
		s := string(c)
		if strings.TrimSpace(s+"x"+s) == "x" {
			n++
			got[c] = true
			if !ws[c] {
				extra += fmt.Sprintf(" %04X", c)
			}
		}
	}
	for c := rune(0); c < 0x3001; c++ {
		if ws[c] && !got[c] {
			missing += fmt.Sprintf(" %04X", c)
		}
	}
	if extra == "" {
		extra = " -"
	}
	if missing == "" {
		missing = " -"
	}
	fmt.Printf("go strings.TrimSpace\t%d\textra%s\tmissing%s\n", n, extra, missing)
}
