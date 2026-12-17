# Check of meaning: 12 "what does this return" items
Expected answers derived from spec/TRAMA-02 (section in brackets). "UNDETERMINED" = the specification does not fix the answer; such an item cannot be scored and must be closed or dropped before the run. "Habit" is the answer a Python or Rust habit gives.

## M1 division of a negative  [s3 Operators]  expected: an error (integer `/` is refused: `div(-7, 2)` is -3, `floor_div(-7, 2)` is -4)   habit: -4 (Python)
```trama
fn m1() -> Int = -7 / 2
```
## M2 remainder of a negative  [s3]  expected: an error (`%` is refused on `Int`: `rem(-7, 3)` is -1, `mod(-7, 3)` is 2)   habit: 2 (Python)
```trama
fn m2() -> Int = -7 % 3
```
## M3 overflow  [s3, s4.3]  expected: panic (not caught by the catch; not a wrapped or big number)   habit: -9223372036854775808 (Rust release), 9223372036854775808 (Python)
```trama
fn m3(x: Int) -> Int = x + 1
fn m3_main() -> Int = m3(9223372036854775807)
```
## M4 Nat below zero  [s3]  expected: panic   habit: -1
The literal 3 takes type Nat from `len` (s3 Literals); "going below zero in Nat is a panic".
```trama
fn m4() -> Nat = len([1, 2]) - 3
```
## M5 order of a map after a key is put again  [s3, s4.4]  UNDETERMINED
"Maps iterate in insertion order" does not say whether a key that is put again keeps its first position (Python: yes -> ["b", "a"]) or moves to the end (-> ["a", "b"]). Also: no prelude function lists keys, so the program below uses iteration over pairs (s3 Constraints).
```trama
fn m5() -> [Str] {
  let m = put(put(put([:], "b", 1), "a", 2), "b", 3)
  var keys = []
  for (k, v) in m { if v > 0 { keys = push(keys, k) } }
  keys
}
```
## M6 update through a second name  [s8]  expected: 1   habit: 9 (Python list aliasing)
```trama
fn m6() -> Int {
  var a = [1, 2, 3]
  let b = a
  a[0] = 9
  b[0]
}
```
## M7 capture by value  [s8]  expected: 2   habit: 11 (Python, JavaScript closures)
```trama
fn m7() -> Int {
  var n = 1
  let f = x => x + n
  n = 10
  f(1)
}
```
## M8 index into text  [s3 Open]  UNDETERMINED: Some(3) (code points) or Some(4) (bytes)
```trama
fn m8() -> Option[Nat] = find("ñandú", "d")
```
## M9 library sum against a loop  [s4.4, s7.1]  expected: m9a = 9223372036854775807, m9b panics
```trama
fn m9a() -> Int = sum([9223372036854775807, 1, -1])
fn m9b() -> Int {
  var t = 0
  for x in [9223372036854775807, 1, -1] { t += x }
  t
}
```
## M10 order inside a pipeline  [s4.4]  expected: [] (the failure of the second stage on the first element is reached before the division by zero on the second element)   habit: panic / ZeroDivisionError
```trama
type Big = | TooBig
fn small(x: Int) -> Int {
  if x > 5 { fail TooBig }
  x
}
fn m10() -> [Int] = [1, 0] |> map(x => div(10, x)) |> map(small) catch { _ => [] }
```
## M11 the end of a range  [nowhere]  UNDETERMINED: [1, 2] or [1, 2, 3]
TRAMA-02 s3 says only that `range(a, b)` "is a list as far as a program can tell". Neither the reference nor the semantics says whether `b` is included.
```trama
fn m11() -> [Int] = range(1, 3)
```
## M12 a Python floor division  [TRAMA-01 s12 item 17]  expected today: 9 (the `//` starts a comment); "closed before stage 1 whatever the census says", so the expected answer changes under the census
```trama
fn m12(total: Int) -> Int {
  let h = total // 2
  h
}
fn m12_main() -> Int = m12(9)
```
