#== sieve_count
def sieve_count(n: int) -> int:
    if n < 3:
        return 0
    composite = bytearray(n)
    count = 0
    for i in range(2, n):
        if not composite[i]:
            count += 1
            for j in range(i * i, n, i):
                composite[j] = 1
    return count
#== apply_swaps
def apply_swaps(xs: list[int], swaps: list[tuple[int, int]]) -> list[int]:
    out = list(xs)
    for a, b in swaps:
        if a < len(out) and b < len(out):
            out[a], out[b] = out[b], out[a]
    return out
#== ledger
from dataclasses import dataclass


@dataclass
class Account:
    name: str
    cents: int


@dataclass
class Transfer:
    src: str
    dst: str
    cents: int


def ledger(accounts: list[Account], transfers: list[Transfer]) -> list[Account]:
    out = [Account(a.name, a.cents) for a in accounts]
    by_name = {a.name: a for a in out}
    for t in transfers:
        if t.src == t.dst:
            continue
        src = by_name.get(t.src)
        dst = by_name.get(t.dst)
        if src is None or dst is None or src.cents < t.cents:
            continue
        src.cents -= t.cents
        dst.cents += t.cents
    return out
#== rpn
def rpn(tokens: list[str]) -> int:
    stack: list[int] = []
    for t in tokens:
        if t in ("+", "-", "*"):
            if len(stack) < 2:
                raise ValueError("too few values")
            b = stack.pop()
            a = stack.pop()
            stack.append(a + b if t == "+" else a - b if t == "-" else a * b)
        else:
            stack.append(int(t))
    if len(stack) != 1:
        raise ValueError("bad expression")
    return stack[0]
#== caesar
def caesar(s: str, k: int) -> str:
    out = []
    for c in s:
        if "a" <= c <= "z":
            out.append(chr((ord(c) - 97 + k) % 26 + 97))
        elif "A" <= c <= "Z":
            out.append(chr((ord(c) - 65 + k) % 26 + 65))
        else:
            out.append(c)
    return "".join(out)
#== rle
from itertools import groupby


def rle(s: str) -> str:
    return "".join(f"{c}{len(list(g))}" for c, g in groupby(s))
#== parse_pairs
def parse_pairs(s: str) -> list[tuple[str, str]]:
    out: dict[str, str] = {}
    for entry in s.split(";"):
        if "=" not in entry:
            continue
        key, value = entry.split("=", 1)
        out[key.strip()] = value.strip()
    return list(out.items())
#== truncate
def truncate(s: str, n: int) -> str:
    return s if len(s) <= n else s[:n] + "..."
#== midpoint
def midpoint(a: int, b: int) -> int:
    return (a + b) // 2
#== checked_sum
def checked_sum(xs: list[int]) -> int | None:
    total = sum(xs)
    return total if -(2**63) <= total < 2**63 else None
#== isqrt
import math


def isqrt(n: int) -> int:
    return math.isqrt(n)
#== format_cents
def format_cents(c: int) -> str:
    sign = "-" if c < 0 else ""
    c = abs(c)
    return f"{sign}{c // 100}.{c % 100:02d}"
