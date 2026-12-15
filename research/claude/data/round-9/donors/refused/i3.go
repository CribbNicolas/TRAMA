// I3: a map literal that repeats a constant key.
package main

import "fmt"

func main() { fmt.Println(len(map[string]int{"a": 1, "a": 2})) }
