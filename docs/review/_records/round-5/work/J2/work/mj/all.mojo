from std.time import perf_counter_ns
from std.random import seed, random_ui64, random_si64
from std.testing import assert_true, assert_equal
@fieldwise_init
struct Order(Copyable, Movable):
    var id: Int
    var customer: String
    var total: Int
    var paid: Bool

@fieldwise_init
struct Total(Copyable, Movable):
    var customer: String
    var total: Int

def by_total_desc(a: Total, b: Total) -> Bool:
    return a.total > b.total

def top(orders: List[Order], n: Int) -> List[Total]:
    var totals = Dict[String, Int]()
    for o in orders:
        if o.paid:
            totals[o.customer] = totals.get(o.customer, 0) + o.total
    var ranked = List[Total]()
    for item in totals.items():
        ranked.append(Total(item.key, item.value))
    sort(ranked, by_total_desc)
    while len(ranked) > n:
        _ = ranked.pop()
    return ranked.copy()
@fieldwise_init
struct PortError(Copyable, Movable):
    var not_a_number: Bool
    var text: String
    var value: Int

def parse_port(text: String) raises PortError -> Int:
    var n: Int
    try:
        n = Int(text.strip())
    except:
        raise PortError(True, text, 0)
    if n <= 0 or n > 65535:
        raise PortError(False, text, n)
    return n

def ports(texts: List[String]) raises PortError -> List[Int]:
    var out = List[Int]()
    for t in texts:
        out.append(parse_port(t))
    return out.copy()
struct Ledger(Movable):
    var balances: Dict[String, Int]
    var count: Int

    def __init__(out self):
        self.balances = Dict[String, Int]()
        self.count = 0

def deposit(mut ledger: Ledger, account: String, amount: Int):
    ledger.balances[account] = ledger.balances.get(account, 0) + amount
    ledger.count += 1

def deposit_all(mut ledger: Ledger, deposits: List[Tuple[String, Int]]):
    for d in deposits:
        deposit(ledger, d[0], d[1])
# Mojo 1.2 has no enum with payloads and no `match`: the tree is an arena of tagged nodes.
@fieldwise_init
struct Node(Copyable, Movable):
    var kind: Int  # 0 Num, 1 Add, 2 Mul, 3 Neg
    var value: Int
    var a: Int
    var b: Int

def eval(nodes: List[Node], i: Int) -> Int:
    var e = nodes[i].copy()
    if e.kind == 0:
        return e.value
    elif e.kind == 1:
        return eval(nodes, e.a) + eval(nodes, e.b)
    elif e.kind == 2:
        return eval(nodes, e.a) * eval(nodes, e.b)
    else:
        return -eval(nodes, e.a)
def is_stale(updated_ns: Int, at_ns: Int, limit_ns: Int) -> Bool:
    return at_ns - updated_ns > limit_ns

def stale_now(updated_ns: Int) -> Bool:
    return is_stale(updated_ns, Int(perf_counter_ns()), 30 * 86400 * 1_000_000_000)
def test_top_is_bounded() raises:
    seed(1)
    for _ in range(200):
        var orders = List[Order]()
        for i in range(Int(random_ui64(0, 30))):
            orders.append(Order(i, String("c", random_ui64(0, 5)), Int(random_si64(-1000, 1000)), random_ui64(0, 2) == 1))
        var n = Int(random_ui64(0, 40))
        assert_true(len(top(orders, n)) <= n)

def main() raises:
    var os: List[Order] = [Order(1, "a", 5, True), Order(2, "b", 7, True), Order(3, "a", 3, True), Order(4, "c", 99, False)]
    var t = top(os, 2)
    print(t[0].customer, t[0].total, t[1].customer, t[1].total)
    var texts: List[String] = ["1", "70000"]
    try:
        print(parse_port(" 80 "))
        _ = ports(texts)
    except e:
        print("out of range", e.value)
    var l = Ledger()
    var ds: List[Tuple[String, Int]] = [("a", 5), ("a", 2)]
    deposit_all(l, ds)
    print(l.balances["a"], l.count)
    var nodes: List[Node] = [Node(0, 2, 0, 0), Node(0, 3, 0, 0), Node(0, 4, 0, 0), Node(2, 0, 1, 2), Node(3, 0, 3, 0), Node(1, 0, 0, 4)]
    print(eval(nodes, 5))
    print(stale_now(Int(perf_counter_ns())))
    test_top_is_bounded()
    print("ok")
