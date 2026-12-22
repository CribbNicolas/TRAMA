# Python

A dynamically typed language with optional annotations. A file is a list of statements run from top to bottom: imports, `def`, `class` and assignments. A name is visible in the module after its definition has run. `#` starts a comment.

## Types

```python
from dataclasses import dataclass
from typing import NewType

@dataclass(frozen=True)
class Point:                                  # record: fields with their types
    x: float
    y: float

UserId = NewType("UserId", int)               # new type for the checker, same representation
Index = dict[str, list[int]]                  # alias
Shape = Point | tuple[Point, Point]           # union

class EmptyInput(Exception):                  # an exception of one's own
    pass
```

Built in: `bool int float str bytes None`, `list[a]`, `dict[k, v]`, `set[a]`, `frozenset[a]`, tuple `tuple[a, b]`, `a | None` for an optional value, `Callable[[a, b], c]` for a function. An `int` has no size limit. Dictionaries iterate in insertion order; sets have no order. Booleans are `True` and `False`, and are integers. On integers `/` gives a float: write `a // b` for the quotient rounded down and `a % b` for its remainder, which takes the sign of `b`; `range(a, b)` stops before `b`. There is no implicit conversion between text and numbers.

## Functions

```python
def area(shape: Shape) -> float:
    match shape:
        case Point(x=x, y=y):
            return x * y
        case (a, b):
            return (b.x - a.x) * (b.y - a.y)

def mean(xs: list[float]) -> float:
    if not xs:
        raise EmptyInput()
    total = 0.0
    for x in xs:
        total += x
    return total / len(xs)
```

Annotations are not checked when the program runs. A function without `return` gives `None`. A default value is made once, when the function is defined: never use a list or a dictionary as a default. A guard in a `match` is `case pattern if condition:`; a `match` with no case that fits does nothing.

## Names and control flow

```python
limit = 10
count = 0
count += 1
q, r = divmod(17, 5)                          # tuples unpack
label = "many" if count > limit else "few"
while count < limit:
    count += 1
```

Also `for i, x in enumerate(xs):`, `break`, `continue`, `return`, `pass`, and `else` after a loop, which runs when no `break` did. A name assigned anywhere in a function is local to it; `nonlocal` and `global` change that. A block does not open a scope: a name bound in a loop is still there after it.

## Comprehensions and lambdas

```python
def top(orders: list[Order], n: int) -> list[tuple[str, int]]:
    totals: dict[str, int] = {}
    for order in orders:
        if order.status == "paid":
            totals[order.customer] = totals.get(order.customer, 0) + order.total
    return sorted(totals.items(), key=lambda pair: pair[1], reverse=True)[:n]
```

- `[f(x) for x in xs if g(x)]` builds a list, `{k: v for k, v in pairs}` a dictionary, `{f(x) for x in xs}` a set, and `(f(x) for x in xs)` a generator, which can be read only once.
- `map` and `filter` give iterators, not lists: wrap them in `list(...)` to index them or read them twice.
- A lambda holds one expression: `lambda x: x + 1`, `lambda a, b: a + b`, `lambda: 0`. It reads the names around it when it is called, not when it is made.

## Building and updating values

```python
from dataclasses import replace

p = Point(x=1.0, y=2.0)
moved = replace(p, y=5.0)
ages = {"ana": 31, "luz": 28}                 # {} is the empty dictionary, set() the empty set
first = [3, 1, 2][0]                          # from 0; -1 is the last; out of range raises IndexError
```

Lists, dictionaries and sets are shared: binding, passing or storing one does not copy it, and a change through one name is seen through the others. Copy with `list(xs)`, `dict(m)` or `copy.deepcopy(x)`. `[[0] * n] * m` repeats the same row: write `[[0] * n for _ in range(m)]`. `==` compares values and `is` identity: use `is` only with `None`.

## Failures

```python
def port(config: dict[str, str]) -> int:
    try:
        return int(config["port"])
    except (KeyError, ValueError):
        return 8080
```

`raise value` stops the function, and the exception passes through the callers until an `except` that names its class or a base of it. `finally` always runs. `int("x")` raises `ValueError`, `m[k]` with `k` absent raises `KeyError`, dividing by zero raises `ZeroDivisionError`. Never write a bare `except:`.

## Strings

`f"{name} has {len(xs)}"` interpolates; `{{` and `}}` are braces. Escapes: `\" \' \\ \n \t \r \x41 \u0041`. Triple quotes hold several lines; `r"..."` keeps the backslashes. A string cannot be changed: its methods return a new one.

## Assertions

```python
def test_top() -> None:
    assert top([], 3) == []
    assert port({}) == 8080
```

An `assert` is dropped when Python runs with `-O`: it is for tests, not for checking input.

## Classes and generators

```python
class Stack:
    def __init__(self) -> None:
        self.items: list[int] = []

    def push(self, x: int) -> None:
        self.items.append(x)

    def __len__(self) -> int:
        return len(self.items)

def pairs(xs: list[int]):
    for i, x in enumerate(xs):
        for y in xs[i + 1:]:
            yield x, y
```

A method takes the object as its first parameter, `self`, and is called without it. An attribute written in the body of the class is shared by every object: set the ones of each object in `__init__`. A name that starts with `_` is private by habit and nothing enforces it. A function with `yield` gives a generator, whose body runs as it is read; `next(g, default)` takes one value. `with open(path, encoding="utf-8") as f:` closes the file at the end of the block. Two objects of a plain class are equal only when they are the same one; those of a `@dataclass` are equal when their fields are, and with `frozen=True` they can be keys of a dictionary.

## Line rules

A block is what is indented under a line that ends with `:`; four spaces, never tabs mixed with spaces. Inside `( )`, `[ ]` and `{ }` line breaks are ignored; elsewhere a line continues only after a `\`. Two statements on one line need `;`.

## Library

What is there without an import, and the modules used most.

```text
lists    len(xs)   xs.append(x)   xs.extend(ys)   xs.insert(i, x)   xs.pop(i)   xs.remove(x)
         xs.index(x)   xs.count(x)   xs.sort(key=f, reverse=b)   xs.reverse()   xs + ys
         xs[a:b:step]   x in xs   sorted(xs, key=f, reverse=b)   reversed(xs)   enumerate(xs, start)
         zip(a, b, strict=b)   sum(xs, start)   min(xs, key=f, default=d)   max(xs, key=f, default=d)
         any(xs)   all(xs)   range(from, to, step)
numbers  abs(x)   round(x, n)   divmod(a, b)   pow(a, b, m)   int(x)   float(x)
         math.floor(x)   math.ceil(x)   math.sqrt(x)   math.gcd(a, b)   math.isnan(x)
         math.isclose(a, b, rel_tol=t)   math.inf
text     str(x)   s.lower()   s.upper()   s.strip(chars)   s.splitlines()   s.split(sep, n)
         sep.join(xs)   s.startswith(p)   s.endswith(p)   s.rjust(n, fill)   s.find(sub)
         s.partition(sep)   s.replace(a, b)   s.isdigit()   s.isalpha()   ord(c)   chr(n)
maps     m.get(k, default)   k in m   m[k] = v   m.pop(k, default)   m.items()   m.keys()
         m.values()   m.setdefault(k, v)   a | b
modules  collections: Counter(xs)   defaultdict(f)   deque(xs)   itertools: permutations(xs, n)
         combinations(xs, n)   product(a, b)   groupby(xs, f)   chain(a, b)   accumulate(xs)
         functools: cache   reduce(f, xs, start)   cmp_to_key(f)   heapq: heappush(h, x)
         heappop(h)   bisect: bisect_left(xs, x)   json: loads(s)   dumps(x)   re: findall(p, s)
         datetime: date.today()   datetime.now(tz)   timedelta(days=n)
```

`xs.sort()` and `xs.reverse()` change the list and return `None`: `ys = xs.sort()` loses it.
