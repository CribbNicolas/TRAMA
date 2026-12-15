# Sixteen tasks

Write each task as one or more named functions (and types if needed). Each task names the function and what it must do. Examples show expected results.

1. top_words(text: string, n) -> list of (word, count): words split on whitespace; the n most frequent, ties broken by first appearance... (any deterministic tie-break is fine). top_words("a b a c b a", 2) == [("a",3),("b",2)]; top_words("", 3) == [].
2. parse_pairs(text) -> map from string to string: one "key=value" per line; blank lines skipped; key and value trimmed; split at the first "=" only. A non-blank line without "=" or with an empty key is an error. parse_pairs("a=1\n\n b = x=y \n") == {"a":"1","b":"x=y"}.
3. merge(intervals: list of (int, int)) -> merged list of intervals sorted by start; touching intervals merge. merge([(5,6),(1,3),(2,4),(6,9)]) == [(1,4),(5,9)].
4. rpn(tokens: list of strings) -> int: evaluate integer reverse Polish notation with + - * /. Errors: stack underflow, division by zero, unknown token, more than one value left, empty input. rpn(["3","4","+","2","*"]) == 14.
5. totals(sales: list of Sale(region: string, amount: int)) -> list of (region, total) sorted by total descending.
6. An LRU cache of capacity n from string keys to int values with get(key) -> optional value (a get counts as use) and put(key, value) (evicts least recently used when full).
7. A ledger of named accounts with integer balances: open(name, initial = 0) (error if the name exists), transfer(from, to, amount) (error if an account is missing or funds are insufficient; on error nothing changes; a transfer to the same account leaves balances unchanged), balance(name).
8. tokenize(source: string) -> list of tokens: identifiers (letter then letters/digits) as ("ident", text), integers as ("num", value), "(" ")" as lparen/rparen, and + - * / = as ("op", text); whitespace skipped; any other character is an error. tokenize("x1 = (42+y)*3") gives ident x1, op =, lparen, num 42, op +, ident y, rparen, op *, num 3.
9. histogram(data: bytes) -> list of 256 counts, one per byte value.
10. matmul(a, b, n, m, p) -> c: a is n×m and b is m×p, both flat row-major lists of ints; return the flat n×p product. Error if the lengths do not match the sizes.
11. primes(n) -> all primes ≤ n, by a sieve. primes(30) == [2,3,5,7,11,13,17,19,23,29]; primes(1) == [].
12. lis(xs: list of int) -> one longest strictly increasing subsequence, in O(n log n).
13. running_median(xs: list of float, w) -> median of each window of w consecutive values (mean of the two middle values when w is even).
14. components(grid: list of rows of bool) -> number of 4-connected groups of true cells. components([]) == 0.
15. nearest(points: list of (float, float), target, k) -> the k points closest to target, closest first (all points if k exceeds their number; empty if k is 0).
16. edit_distance(a: string, b: string) -> Levenshtein distance. edit_distance("kitten","sitting") == 3.
