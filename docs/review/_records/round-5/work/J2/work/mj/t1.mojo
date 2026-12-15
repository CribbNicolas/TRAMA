from std.collections import Dict, List, Optional
from std.utils import Variant

@fieldwise_init
struct PortError(Copyable, Movable, Writable):
    var code: Int

def parse_port(text: String) raises PortError -> Int:
    var n = 0
    try:
        n = Int(text.strip())
    except e:
        raise PortError(1)
    if n <= 0 or n > 65535:
        raise PortError(2)
    return n

def bump(mut counts: Dict[String, Int], key: String):
    counts[key] = counts.get(key, 0) + 1

def main() raises:
    var d = Dict[String, Int]()
    bump(d, "a"); bump(d, "a"); bump(d, "b")
    var e = d.copy()
    bump(e, "a")
    for item in d.items():
        print(item.key, item.value)
    try:
        print(parse_port(" 80 "))
        print(parse_port("x"))
    except err:
        print("err", err.code)
    var xs = [3, 1, 2]
    sort(xs)
    print(xs)
